import json
import os
from glob import glob

def main():
    base_dir = os.path.join("data", "processed", "indexes", "hydra_harness")
    reports = sorted(glob(os.path.join(base_dir, "*_report.json")))
    summary = {
        "count": 0,
        "items": []
    }

    for report_path in reports:
        try:
            with open(report_path, "r", encoding="utf-8") as f:
                report = json.load(f)
        except Exception:
            # Skip unreadable reports deterministically
            continue

        basename = os.path.basename(report_path).replace("_report.json", "")
        harness = os.path.join(base_dir, f"{basename}_static.html")
        screenshot = os.path.join(base_dir, f"{basename}_output.png")

        item = {
            "name": basename,
            "input_source": report.get("input_source"),
            "snippet_present": report.get("snippet_present"),
            "snippet_source": report.get("snippet_source"),
            "snippet_chars": report.get("snippet_chars"),
            "duration_ms": report.get("duration_ms"),
            "harness": harness,
            "screenshot": screenshot,
            "report": report_path,
        }
        summary["items"].append(item)

    summary["count"] = len(summary["items"])
    out_path = os.path.join(base_dir, "summary.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(json.dumps({
        "success": True,
        "output": out_path,
        "count": summary["count"]
    }))

if __name__ == "__main__":
    main()