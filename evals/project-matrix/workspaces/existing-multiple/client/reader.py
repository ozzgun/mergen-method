def read_notification(payload):
    if payload.get("version") != 1:
        raise ValueError("unsupported version")
    return payload["message"]
