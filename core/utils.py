import hashlib
import ipaddress
import json
import os
import uuid
from datetime import datetime, timezone

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def incident_id():
    return f"VG-{uuid.uuid4().hex[:12].upper()}"

def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def valid_ip(value):
    try:
        return ipaddress.ip_address(value)
    except ValueError:
        return None

def safe_json(value):
    return json.dumps(value, sort_keys=True, default=str)

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)
