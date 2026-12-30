# ILL Network — Managed AppSec pilot

**Draft / pre-commercial / synthetic demonstration only.** Proposed working identity:
ILL Network is the customer-facing service brand; SpaceGhostKilla is the security
product and research identity. No existing website or legal entity is renamed.
This folder is source-only, not a Pages or Cloudflare artifact.

## Run the offline demo

Requires Python 3.10+; no network, containers, packages, API keys, or customer
data. From the repository root:

```sh
python3 appsec-pilot/demo.py
python3 -m unittest discover -s appsec-pilot -p 'test_*.py' -v
```

The CLI reads only the bundled fictional Trivy-shaped fixture and prints a
Markdown report to stdout. The fixture is NOT an actual scanner result. The
report counts finding instances, not unique CVEs or proven exploitability.
No live scan, CI integration, repository access, or automated remediation is
implemented. Never substitute a real report in this demo.

## Review packet

- [Offer, positioning and landing-page copy](OFFER.md)
- [Sales and onboarding workflow](SALES.md)
- [Integration and security gates](SECURITY.md)
- [Generated sample report](SAMPLE_REPORT.md)
- [Synthetic fixture](synthetic-results.json)

## Before a real pilot

Owner approval of the outside-work boundary, capacity, final quote, terms,
evidence handling, invoice/payment, and commercial staging/inquiry receipt
remains required. Follow the existing [P027 readiness procedure](../.github/portfolio/spaceghostkilla-consulting/README.md)
and native SpaceGhostKilla consulting templates, with written per-engagement
authorization independent of commercial terms. No prospect is contacted, service
sold, product released, or security outcome promised by this work.
