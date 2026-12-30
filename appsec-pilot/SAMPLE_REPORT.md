# ILL Network | Managed AppSec — sample report
Powered by SpaceGhostKilla

**SYNTHETIC DEMO — no actual scan or customer findings.**

## Executive snapshot

| Finding type | CRITICAL | HIGH | MEDIUM | LOW | UNKNOWN | Total |
|---|---:|---:|---:|---:|---:|---:|
| Vulnerabilities | 1 | 2 | 1 | 1 | 1 | 6 |
| Misconfigurations | 0 | 1 | 1 | 0 | 0 | 2 |
| Secret indicators | 0 | 1 | 0 | 0 | 0 | 1 |
| All instances | 1 | 4 | 2 | 1 | 1 | 9 |

**Illustrative policy outcome:** HOLD — hypothetical high/critical threshold

## Human review priorities

1. Validate high/critical dependency findings, applicability and available fixes in an authorized environment.
2. Review configuration findings with the build owner; propose changes for approval.
3. Investigate any secret indicators in a restricted channel; do not include secret values in reports.
4. Resolve unknown severity, evidence gaps and coverage before any release decision.

## Limitations

These counts are fictional finding instances, not unique vulnerabilities. This demo does not measure coverage,
exploitability, database freshness, actual risk, SBOM completeness or compliance. A scan is not assurance.
No CI/CD gate has been executed. A human must authorize any real scan, decision or remediation.
