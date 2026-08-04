#!/usr/bin/env python3

import json
import pathlib
import re
import sys

FUNC_PATTERN = re.compile(
    r'^\s*(?:static\s+)?(?:inline\s+)?'
    r'(?:const\s+)?(?:unsigned\s+|signed\s+)?'
    r'[\w\s\*]+\s+([A-Za-z_]\w*)\s*\([^;]*\)\s*\{?$'
)

RULES = {
    "TAB001": "Tab character found",
    "WS001": "Trailing whitespace",
    "IND001": "Indentation is not a multiple of four spaces",
    "FUNC001": "Function name must be snake_case",
}

violations = []

sarif = {
    "version": "2.1.0",
    "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
    "runs": [{
        "tool": {
            "driver": {
                "name": "C Style Checker",
                "rules": [
                    {
                        "id": rid,
                        "shortDescription": {
                            "text": desc
                        }
                    }
                    for rid, desc in RULES.items()
                ]
            }
        },
        "results": []
    }]
}


def add_issue(rule, file, line, message):

    violations.append({
        "rule": rule,
        "file": str(file),
        "line": line,
        "message": message
    })

    sarif["runs"][0]["results"].append({
        "ruleId": rule,
        "level": "warning",
        "message": {
            "text": message
        },
        "locations": [{
            "physicalLocation": {
                "artifactLocation": {
                    "uri": str(file)
                },
                "region": {
                    "startLine": line
                }
            }
        }]
    })


def check_file(path):

    with open(path, encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    for lineno, line in enumerate(lines, start=1):

        if "\t" in line:
            add_issue(
                "TAB001",
                path,
                lineno,
                "Tab character found"
            )

        if line.rstrip("\n").rstrip() != line.rstrip("\n"):
            add_issue(
                "WS001",
                path,
                lineno,
                "Trailing whitespace"
            )

        stripped = line.lstrip(" ")

        if stripped and stripped != "\n":
            indent = len(line) - len(stripped)

            if indent % 4:
                add_issue(
                    "IND001",
                    path,
                    lineno,
                    "Indentation is not multiple of four spaces"
                )

        m = FUNC_PATTERN.match(line)

        if m:
            name = m.group(1)

            if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
                add_issue(
                    "FUNC001",
                    path,
                    lineno,
                    f"Function '{name}' should be snake_case"
                )


def generate_report():

    counts = {}

    for v in violations:
        counts[v["rule"]] = counts.get(v["rule"], 0) + 1

    with open("report.md", "w") as f:

        f.write("## C Style Report\n\n")

        if not violations:
            f.write("✅ No issues found.\n")
            return

        f.write("| Rule | Count |\n")
        f.write("|------|------:|\n")

        for rule, count in sorted(counts.items()):
            f.write(f"| {rule} | {count} |\n")

        f.write(f"\n**Total Issues:** {len(violations)}\n\n")

        f.write("| File | Line | Rule |\n")
        f.write("|------|-----:|------|\n")

        for v in violations:
            f.write(
                f"| {v['file']} | {v['line']} | {v['message']} |\n"
            )


def generate_sarif():

    with open("results.sarif", "w") as f:
        json.dump(sarif, f, indent=2)


def main():

    files = [
        pathlib.Path(f)
        for f in sys.argv[1:]
        if pathlib.Path(f).suffix in (".c", ".h")
    ]

    if not files:
        print("No C files to check.")
        generate_report()
        generate_sarif()
        return 0

    for file in files:

        if file.exists():
            check_file(file)

    generate_report()
    generate_sarif()

    if violations:

        print("Style violations found:\n")

        for v in violations:
            print(
                f"{v['file']}:{v['line']} {v['message']}"
            )

        print(f"\nTotal Issues: {len(violations)}")
        return 1

    print("Style check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())