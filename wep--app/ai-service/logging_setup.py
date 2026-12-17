"""Logging for every SocialNinja service.

Always: one JSON line per record on stdout (Docker and Heroku collect stdout).
Optional, switched on by environment variables:
  PAPERTRAIL_HOST + PAPERTRAIL_PORT      -> syslog over UDP to Papertrail
  CORALOGIX_PRIVATE_KEY (+ CORALOGIX_DOMAIN, CORALOGIX_APP)
                                         -> batched HTTPS shipping to Coralogix
Nothing here ever raises into the app: a log service being down must not break a request.

NOTE: the same file lives in backend/app/logging_setup.py. Keep the two copies in step.
"""
import atexit
import json
import logging
import logging.handlers
import os
import queue
import socket
import threading
from datetime import datetime, timezone

import requests

_SKIP = ("urllib3", "requests")  # never ship our own HTTP client logs (would loop)


class JsonFormatter(logging.Formatter):
    def __init__(self, service):
        super().__init__()
        self.service = service

    def format(self, record):
        out = {
            "ts": datetime.fromtimestamp(record.created, timezone.utc).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "service": self.service,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        for key in ("request_id", "user_id", "job_id", "path", "method", "status", "ms", "kind"):
            if hasattr(record, key):
                out[key] = getattr(record, key)
        if record.exc_info:
            out["error"] = self.formatException(record.exc_info)
        return json.dumps(out, default=str)


class CoralogixHandler(logging.Handler):
    """Queues records and posts them in batches from a background thread."""

    SEVERITY = {logging.DEBUG: 1, logging.INFO: 3, logging.WARNING: 4, logging.ERROR: 5, logging.CRITICAL: 6}

    def __init__(self, private_key, domain, app_name, subsystem, flush_every=2.0, batch=100):
        super().__init__()
        self.url = f"https://ingress.{domain}/logs/v1/singles"
        self.headers = {"Authorization": f"Bearer {private_key}", "Content-Type": "application/json"}
        self.app_name, self.subsystem = app_name, subsystem
        self.host = socket.gethostname()
        self.q = queue.Queue(maxsize=10_000)
        self.flush_every, self.batch = flush_every, batch
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="coralogix-shipper", daemon=True)
        self._thread.start()
        atexit.register(self.close)

    def emit(self, record):
        if record.name.startswith(_SKIP):
            return
        try:
            self.q.put_nowait({
                "applicationName": self.app_name,
                "subsystemName": self.subsystem,
                "computerName": self.host,
                "severity": self.SEVERITY.get(record.levelno, 3),
                "text": self.format(record),
                "timestamp": record.created * 1000,
            })
        except queue.Full:
            pass  # drop rather than block the request

    def _drain(self):
        items = []
        while len(items) < self.batch:
            try:
                items.append(self.q.get_nowait())
            except queue.Empty:
                break
        if items:
            try:
                requests.post(self.url, headers=self.headers, json=items, timeout=5)
            except requests.RequestException:
                pass

    def _run(self):
        while not self._stop.wait(self.flush_every):
            while not self.q.empty():
                self._drain()

    def close(self):
        self._stop.set()
        while not self.q.empty():
            self._drain()
        super().close()


def setup_logging(service):
    level = os.environ.get("LOG_LEVEL", "INFO").upper()
    root = logging.getLogger()
    if getattr(root, "_sn_configured", False):
        return logging.getLogger(service)
    root.handlers.clear()
    root.setLevel(level)

    stdout = logging.StreamHandler()
    stdout.setFormatter(JsonFormatter(service))
    root.addHandler(stdout)

    host, port = os.environ.get("PAPERTRAIL_HOST"), os.environ.get("PAPERTRAIL_PORT")
    if host and port:
        try:
            pt = logging.handlers.SysLogHandler(address=(host, int(port)))
            pt.setFormatter(logging.Formatter(f"socialninja {service}: %(levelname)s %(name)s %(message)s"))
            root.addHandler(pt)
        except (OSError, ValueError) as e:
            root.warning("Papertrail logging is off: %s", e)

    key = os.environ.get("CORALOGIX_PRIVATE_KEY")
    if key:
        cx = CoralogixHandler(
            key,
            os.environ.get("CORALOGIX_DOMAIN", "coralogix.com"),
            os.environ.get("CORALOGIX_APP", "socialninja"),
            service,
        )
        cx.setFormatter(JsonFormatter(service))
        root.addHandler(cx)

    for noisy in ("urllib3", "werkzeug"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    root._sn_configured = True
    return logging.getLogger(service)

