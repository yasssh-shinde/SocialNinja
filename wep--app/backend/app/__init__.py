import logging
import time
import uuid

from flask import Flask, g, jsonify, redirect, request, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from .config import Config
from .errors import ApiError
from .logging_setup import setup_logging
from .models import Session, init_db


def create_app():
    setup_logging("api")
    log = logging.getLogger("api.http")
    init_db(Config.DATABASE_URL)
    Config.load_secret()

    dist = Config.FRONTEND_DIST
    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
    CORS(app, resources={r"/api/*": {"origins": Config.CORS_ORIGINS}})

    from .routes import api
    app.register_blueprint(api)

    @app.before_request
    def _start():
        g.t0 = time.perf_counter()
        rid = request.headers.get("X-Request-ID", "")
        g.request_id = rid if 8 <= len(rid) <= 64 and rid.replace("-", "").isalnum() else uuid.uuid4().hex

    @app.after_request
    def _finish(resp):
        resp.headers["X-Request-ID"] = g.get("request_id", "")
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        if request.path.startswith("/api/") and request.path != "/api/health":
            log.info("%s %s %s", request.method, request.path, resp.status_code, extra={
                "request_id": g.get("request_id"), "method": request.method, "path": request.path,
                "status": resp.status_code, "ms": round((time.perf_counter() - g.get("t0", time.perf_counter())) * 1000, 1),
                "user_id": getattr(g.get("user"), "id", None)})
        return resp

    @app.teardown_appcontext
    def _close(exc=None):
        Session.remove()

    @app.errorhandler(ApiError)
    def _api_error(e):
        return jsonify({"error": e.message}), e.status

    @app.errorhandler(HTTPException)
    def _http_error(e):
        if request.path.startswith("/api/"):
            return jsonify({"error": e.description if e.code != 404 else "Not found"}), e.code
        return e

    @app.errorhandler(Exception)
    def _crash(e):
        Session.rollback()
        log.exception("Unhandled error", extra={"request_id": g.get("request_id"), "path": request.path})
        return jsonify({"error": "Something went wrong on our side. Please try again."}), 500

    # "/app/..." is the React web app; everything else is the marketing website.
    site = Config.WEBSITE_DIR

    @app.get("/app")
    def _app_redirect():
        return redirect("/app/", 301)

    @app.get("/app/", defaults={"path": ""})
    @app.get("/app/<path:path>")
    def _webapp(path):
        if not (dist / "index.html").exists():
            return jsonify({"error": "The web app is not built. Run start.bat (or npm run build in frontend/)."}), 503
        if path and (dist / path).is_file():
            return send_from_directory(dist, path, max_age=31536000 if path.startswith("assets/") else 0)
        return send_from_directory(dist, "index.html", max_age=0)

    @app.get("/", defaults={"path": ""})
    @app.get("/<path:path>")
    def _website(path):
        if path.startswith("api/"):
            return jsonify({"error": "Not found"}), 404
        if not (site / "index.html").exists():
            return redirect("/app/")
        path = path or "index.html"
        for candidate in (path, f"{path}.html", f"{path.rstrip('/')}/index.html"):
            try:
                if (site / candidate).resolve().is_relative_to(site.resolve()) and (site / candidate).is_file():
                    return send_from_directory(site, candidate, max_age=3600 if candidate.endswith((".css", ".js", ".webp", ".jpg", ".png", ".svg", ".zip")) else 0)
            except (OSError, ValueError):
                break
        if (site / "404.html").exists():
            return send_from_directory(site, "404.html", max_age=0), 404
        return "Not found", 404

    return app
