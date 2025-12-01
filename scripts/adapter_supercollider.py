#!/usr/bin/env python3
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time


def read_code_from_file(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def write_temp_code(code: str) -> str:
    # Create a temporary .scd file to run with sclang
    fd, tmp_path = tempfile.mkstemp(suffix=".scd", prefix="adapter_sc_")
    with os.fdopen(fd, "w", encoding="utf-8", errors="ignore") as f:
        f.write(code)
    return tmp_path


def run_sclang_on_file(sclang_bin: str, file_path: str, timeout_sec: int) -> dict:
    cmd = [sclang_bin, file_path]
    start = time.time()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
        duration_ms = int((time.time() - start) * 1000)
        return {
            "cmd": " ".join(cmd),
            "exit_code": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "duration_ms": duration_ms,
            "success": proc.returncode == 0,
        }
    except subprocess.TimeoutExpired as e:
        duration_ms = int((time.time() - start) * 1000)
        return {
            "cmd": " ".join(cmd),
            "exit_code": None,
            "stdout": e.stdout or "",
            "stderr": (e.stderr or "") + f"\nTimeout after {timeout_sec}s",
            "duration_ms": duration_ms,
            "success": False,
        }
    except Exception as e:
        duration_ms = int((time.time() - start) * 1000)
        return {
            "cmd": " ".join(cmd),
            "exit_code": None,
            "stdout": "",
            "stderr": f"Adapter error: {e}",
            "duration_ms": duration_ms,
            "success": False,
        }


def main():
    parser = argparse.ArgumentParser(
        description="SuperCollider adapter: run sclang on real code and parse output deterministically"
    )
    parser.add_argument(
        "--code-file",
        help="Path to a file containing SuperCollider code (e.g., from data/raw/supercollider_docs)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="Timeout in seconds for sclang execution",
    )
    parser.add_argument(
        "--output-json",
        default="data/processed/indexes/adapter_supercollider_report.json",
        help="Path to write the JSON report",
    )

    args = parser.parse_args()

    # Verify sclang availability
    sclang_bin = shutil.which("sclang")
    report = {
        "sclang_found": bool(sclang_bin),
        "sclang_bin": sclang_bin or "",
        "input_source": args.code_file or "",
        "mode": "compile",
    }

    if not args.code_file:
        print("--code-file is required and must point to real docs-derived code", file=sys.stderr)
        sys.exit(2)

    # Read code from file
    try:
        code = read_code_from_file(args.code_file)
        report["code_chars"] = len(code)
    except Exception as e:
        report["error"] = f"Failed to read code file: {e}"
        os.makedirs(os.path.dirname(args.output_json), exist_ok=True)
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(json.dumps(report, indent=2))
        sys.exit(1)

    # If sclang is available, run it; otherwise record a deterministic skip
    if sclang_bin:
        tmp_path = write_temp_code(code)
        try:
            run_result = run_sclang_on_file(sclang_bin, tmp_path, args.timeout)
            report.update(run_result)
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass
    else:
        report.update({
            "success": False,
            "exit_code": None,
            "stdout": "",
            "stderr": "sclang not found on PATH; compile step skipped",
            "duration_ms": 0,
        })

    # Write report
    os.makedirs(os.path.dirname(args.output_json), exist_ok=True)
    with open(args.output_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Print to stdout for immediate inspection
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()