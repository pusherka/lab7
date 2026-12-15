"""Fail when detect-secrets reports a secret in application source."""

import json
import subprocess
import sys


def main() -> int:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "detect_secrets",
            "scan",
            "--all-files",
            "gateway",
            "storage_service",
            "scripts",
            "k8s",
            "--exclude-files",
            r"k8s/secret\.yaml$",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        print(result.stderr or result.stdout, file=sys.stderr)
        return result.returncode
    findings = json.loads(result.stdout)["results"]
    for path, issues in sorted(findings.items()):
        for issue in issues:
            print(f"{path}:{issue['line_number']}: {issue['type']}")
    if findings:
        print("Secret gate failed")
        return 1
    print("Secret gate passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
