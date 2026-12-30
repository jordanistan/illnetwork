# Tooling and release gates

## Candidate upstream

- Trivy: https://github.com/aquasecurity/trivy (Apache-2.0 project license;
  check the exact release, included components and redistribution obligations).
- Reporting formats: https://trivy.dev/docs/latest/guide/configuration/reporting/
- Releases: https://github.com/aquasecurity/trivy/releases
- March 2026 supply-chain incident advisory:
  https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23

Research snapshot 2026-12-30: the upstream release page listed v0.77.0,
and the advisory documents compromise of release/action distribution in March.
A version or tag alone is not verification. No Trivy executable, image, database,
action, model, or dependency was downloaded, installed or run for this pilot.

## Planned implementation after explicit gates

1. Re-check official advisories and releases; validate origin and immutable
   digest or commit, cryptographic release evidence, signatures/attestations,
   software bill of materials, full dependency licenses, and database source
   and age. Document the verified values; reject mutable tags.
2. Start with a disposable authorized fixture repository and isolate the scan
   runtime, no Docker socket, no production credentials, read-only source,
   resource bounds and restricted network with narrowly approved update path.
3. Test scanner JSON schema, exit/error handling, stale or missing DB, timeout,
   scan-target coverage, false positives, suppressed results and severity
   unknowns; fail closed on incomplete evidence. Separate vulnerabilities,
   misconfigurations and secret indicators. Do not upload raw secret matches
   or repository paths to models, GitHub issues or reports.
4. Generate a redacted report locally; keep raw results in a private,
   access-controlled per-client channel with agreed deletion/retention.
   No automated transfer, model access, or external execution by default.
5. In a customer-controlled sandbox start with advisory-only checks, pinned
   refs, minimum read-only permission, no production secrets, no untrusted
   PR execution with privileged credentials, and no automatic fixes.
6. Review policy thresholds with the customer; validate behavior and rollback
   before explicitly approved blocking enforcement. SBOM is a separate
   deliverable and cannot be inferred from finding counts.
7. Verify dependencies and customer data controls before operational use;
   review every report and obtain written client acceptance.

No current tool integrations or production permissions are enabled. Existing
P004/P027 gates, owner-only decisions, client authorization and preserve-site
requirements remain in force.
