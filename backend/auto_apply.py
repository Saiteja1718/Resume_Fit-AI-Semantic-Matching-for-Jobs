from pathlib import Path
from datetime import datetime
import json

def simulate_apply(log_dir: Path, payload: dict) -> Path:
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
    p = log_dir / f"apply_{ts}.json"
    payload = dict(payload)
    payload["timestamp_utc"] = datetime.utcnow().isoformat() + "Z"
    p.write_text(json.dumps(payload, indent=2))
    return p
