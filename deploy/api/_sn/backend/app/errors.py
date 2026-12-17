class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status, self.message = status, message


def body():
    from flask import request
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError(400, "Send a JSON object")
    return data


def text(data, key, limit, required=False, label=None):
    value = str(data.get(key) or "").strip()[:limit]
    if required and not value:
        raise ApiError(400, f"{label or key.capitalize()} is required")
    return value
