"""Fixed-window rate limit: shared across web dynos through Redis, in-process if Redis is not there."""
import threading
import time

from .config import Config

_local, _lock = {}, threading.Lock()
_client = None
_down_until = 0.0  # after a Redis error, skip Redis for a while instead of waiting on it every request


def _redis():
    global _client
    if not Config.REDIS_URL or Config.CELERY_EAGER:
        return None
    if _client is None:
        import redis  # only needed when Redis is in use
        kw = {"ssl_cert_reqs": None} if Config.REDIS_URL.startswith("rediss://") else {}
        _client = redis.Redis.from_url(Config.REDIS_URL, socket_timeout=1, socket_connect_timeout=1, **kw)
    return _client


def allow(key, limit, window=60):
    global _down_until
    bucket = f"rl:{key}:{int(time.time() // window)}"
    r = _redis() if time.time() >= _down_until else None
    if r is not None:
        try:
            pipe = r.pipeline()
            pipe.incr(bucket)
            pipe.expire(bucket, window + 5)
            count, _ = pipe.execute()
            return count <= limit
        except Exception:  # redis.RedisError
            _down_until = time.time() + 30
    now = time.time()
    with _lock:
        for k in [k for k, (_, exp) in _local.items() if exp < now]:
            del _local[k]
        count, exp = _local.get(bucket, (0, now + window))
        _local[bucket] = (count + 1, exp)
        return count + 1 <= limit
