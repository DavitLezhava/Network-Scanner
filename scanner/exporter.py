import json
from datetime import datetime, timezone
from pathlib import Path


def export_to_json(target: str, hosts: list[dict], output_path: str) -> str:
    """Save structured scan results to a JSON file."""
    report = {
        "scan_metadata": {
            "target": target,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "total_hosts_up": len(hosts)
        },
        "hosts": hosts
    }

    file_path = Path(output_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)

    return str(file_path.resolve())