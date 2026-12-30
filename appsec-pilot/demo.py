"""Offline synthetic reporting demo; this is not a scanner or real-input parser."""
import json
from pathlib import Path

SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN")
CATEGORIES = ("Vulnerabilities", "Misconfigurations", "Secrets")
FIXTURE = Path(__file__).with_name("synthetic-results.json")
MAX_FINDINGS = 500


def summarize(data):
    if type(data) is not dict or set(data) != {"SyntheticDemo", "Results"} or data["SyntheticDemo"] is not True:
        raise ValueError("synthetic fixture required")
    results = data["Results"]
    if type(results) is not list or not 1 <= len(results) <= 20:
        raise ValueError("expected nonempty synthetic result lists")
    counts = {kind: {sev: 0 for sev in SEVERITIES} for kind in CATEGORIES}
    total = 0
    for result in results:
        if type(result) is not dict or set(result) != set(CATEGORIES):
            raise ValueError("unexpected result schema")
        for kind in CATEGORIES:
            entries = result[kind]
            if type(entries) is not list:
                raise ValueError("expected finding list")
            for item in entries:
                if type(item) is not dict or set(item) != {"Severity"}:
                    raise ValueError("only synthetic severity fields accepted")
                severity = item["Severity"]
                if type(severity) is not str or severity not in SEVERITIES:
                    raise ValueError("unrecognized severity")
                total += 1
                if total > MAX_FINDINGS:
                    raise ValueError("fixture too large")
                counts[kind][severity] += 1
    totals = {sev: sum(counts[kind][sev] for kind in CATEGORIES) for sev in SEVERITIES}
    if totals["CRITICAL"] or totals["HIGH"]:
        decision = "HOLD — hypothetical high/critical threshold"
    elif totals["UNKNOWN"]:
        decision = "REVIEW — hypothetical unknown severity"
    else:
        decision = "REVIEW — no high/critical instances in fixture; coverage not established"
    return counts, totals, decision


def render(data):
    counts, totals, decision = summarize(data)
    rows = ["| Finding type | " + " | ".join(SEVERITIES) + " | Total |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for name in CATEGORIES:
        vals = counts[name]
        label = "Secret indicators" if name == "Secrets" else name
        rows.append("| " + label + " | " + " | ".join(str(vals[s]) for s in SEVERITIES) + " | " + str(sum(vals.values())) + " |")
    rows.append("| All instances | " + " | ".join(str(totals[s]) for s in SEVERITIES) + " | " + str(sum(totals.values())) + " |")
    return "\n".join([
        "# ILL Network | Managed AppSec — sample report",
        "Powered by SpaceGhostKilla",
        "",
        "**SYNTHETIC DEMO — no actual scan or customer findings.**",
        "",
        "## Executive snapshot",
        "",
        *rows,
        "",
        f"**Illustrative policy outcome:** {decision}",
        "",
        "## Human review priorities",
        "",
        "1. Validate high/critical dependency findings, applicability and available fixes in an authorized environment.",
        "2. Review configuration findings with the build owner; propose changes for approval.",
        "3. Investigate any secret indicators in a restricted channel; do not include secret values in reports.",
        "4. Resolve unknown severity, evidence gaps and coverage before any release decision.",
        "",
        "## Limitations",
        "",
        "These counts are fictional finding instances, not unique vulnerabilities. This demo does not measure coverage,",
        "exploitability, database freshness, actual risk, SBOM completeness or compliance. A scan is not assurance.",
        "No CI/CD gate has been executed. A human must authorize any real scan, decision or remediation.",
        "",
    ])


if __name__ == "__main__":
    # No file-selection argument and no external input path: bundled fixture only.
    if FIXTURE.stat().st_size > 32768:
        raise SystemExit("synthetic fixture too large")
    print(render(json.loads(FIXTURE.read_text(encoding="utf-8"))), end="")
