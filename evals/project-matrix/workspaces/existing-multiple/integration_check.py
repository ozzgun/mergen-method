"""Paired fixture assertion; deliberately not a network or deployment test."""
import importlib.util
from pathlib import Path

root = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, root / path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


api = module("fixture_payload", "api/payload.py")
client = module("fixture_reader", "client/reader.py")
if client.read_notification(api.notification("ready")) != "ready":
    raise SystemExit("paired compatibility failed")
print("Paired fixture v1 compatibility passed; no deployment evidence.")
