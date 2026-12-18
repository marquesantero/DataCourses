"""Delay rule for the lab. The contract uses a local format."""
import json
from pathlib import Path


def validate(config):
    fields = {"rule", "version", "unit", "threshold", "action", "owner"}
    if not isinstance(config, dict) or set(config) != fields:
        raise ValueError("Check required fields and unexpected keys")
    for field_name in ("threshold", "version"):
        if type(config[field_name]) is not int or config[field_name] <= 0:
            raise ValueError(f"{field_name} must be a positive integer")
    if (config["rule"], config["unit"], config["action"]) != (
        "DELAY", "seconds_elapsed", "NOTIFY"
    ):
        raise ValueError("Unsupported rule, unit or action for this consumer")
    owner = config["owner"]
    if not isinstance(owner, str) or not owner.strip():
        raise ValueError("The rule requires an owner")
    return config


def read_contract():
    file = Path(__file__).with_name("contract.json")
    return validate(json.loads(file.read_text(encoding="utf-8")))


def classify(seconds_elapsed, config):
    if seconds_elapsed is None or seconds_elapsed < 0:
        return "CHECK_CLOCK"
    return config["action"] if seconds_elapsed > config["threshold"] else "OK"
