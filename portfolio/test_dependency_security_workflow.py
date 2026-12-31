#!/usr/bin/env python3
"""Fail-closed policy tests for the central dependency-security workflow."""

from pathlib import Path
import re
import unittest


CHECKOUT_SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"
DEPENDENCY_REVIEW_SHA = "bbc44d14a204704ccc493733616cd1e93a0321ec"
SETUP_PYTHON_SHA = "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"
PIP_AUDIT_SHA = "1220774d901786e6f652ae159f7b6bc8fea6d266"
TRIVY_SHA = "ed142fd0673e97e23eac54620cfb913e5ce36c25"
ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/dependency-security.yml"
EXPECTED_WORKFLOW = """name: Dependency Security

on:
  pull_request:
  push:
    branches:
      - main
  schedule:
    - cron: "37 14 * * 1"
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: dependency-security-${{ github.ref }}
  cancel-in-progress: true

jobs:
  dependency-review:
    name: Dependency review
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
      pull-requests: write
    steps:
      - name: Checkout repository
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false

      - name: Review dependency changes
        uses: actions/dependency-review-action@bbc44d14a204704ccc493733616cd1e93a0321ec # v5.0.1
        with:
          fail-on-severity: moderate
          comment-summary-in-pr: on-failure
          retry-on-snapshot-warnings: true
          show-openssf-scorecard: true

  python-audit:
    name: Audit Python requirements
    runs-on: ubuntu-latest
    timeout-minutes: 15
    strategy:
      fail-fast: false
      matrix:
        requirements:
          - scanner/requirements.txt
          - Illnet-Rx/scanner/requirements.txt
    steps:
      - name: Checkout repository
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false

      - name: Set up Python
        uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
        with:
          python-version: "3.12"
          cache: pip

      - name: Audit ${{ matrix.requirements }}
        uses: pypa/gh-action-pip-audit@1220774d901786e6f652ae159f7b6bc8fea6d266 # v1.1.0
        with:
          inputs: ${{ matrix.requirements }}
          vulnerability-service: osv

  filesystem-audit:
    name: Audit repository dependencies
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - name: Checkout repository
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false

      - name: Scan dependency manifests and container inputs
        uses: aquasecurity/trivy-action@ed142fd0673e97e23eac54620cfb913e5ce36c25 # v0.36.0
        with:
          scan-type: fs
          scan-ref: .
          scanners: vuln
          vuln-type: os,library
          severity: HIGH,CRITICAL
          ignore-unfixed: true
          exit-code: "1"
"""


class DependencySecurityWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text()

    def test_complete_workflow_contract_is_exact(self) -> None:
        self.assertEqual(WORKFLOW.read_bytes(), EXPECTED_WORKFLOW.encode("utf-8"))

    def test_triggers_permissions_and_concurrency_are_exact(self) -> None:
        self.assertIn("pull_request:\n", self.workflow)
        self.assertIn("push:\n    branches:\n      - main", self.workflow)
        self.assertIn('schedule:\n    - cron: "37 14 * * 1"', self.workflow)
        self.assertIn("workflow_dispatch:", self.workflow)
        self.assertNotIn("pull_request_target", self.workflow)
        self.assertEqual(self.workflow.count("permissions:\n  contents: read"), 1)
        self.assertIn("group: dependency-security-${{ github.ref }}", self.workflow)
        self.assertIn("cancel-in-progress: true", self.workflow)

    def test_jobs_are_bounded_and_checkout_credentials_are_disabled(self) -> None:
        for job in ("dependency-review", "python-audit", "filesystem-audit"):
            with self.subTest(job=job):
                self.assertEqual(self.workflow.count(f"\n  {job}:\n"), 1)
        self.assertEqual(self.workflow.count("runs-on: ubuntu-latest"), 3)
        self.assertEqual(self.workflow.count("timeout-minutes: 15"), 3)
        self.assertEqual(self.workflow.count("persist-credentials: false"), 3)
        self.assertEqual(self.workflow.count("pull-requests: write"), 1)

    def test_audit_inputs_and_failure_thresholds_are_exact(self) -> None:
        for value in (
            "fail-on-severity: moderate",
            "comment-summary-in-pr: on-failure",
            "- scanner/requirements.txt",
            "- Illnet-Rx/scanner/requirements.txt",
            'python-version: "3.12"',
            "vulnerability-service: osv",
            "scan-type: fs",
            "scanners: vuln",
            "vuln-type: os,library",
            "severity: HIGH,CRITICAL",
            "ignore-unfixed: true",
            'exit-code: "1"',
        ):
            with self.subTest(value=value):
                self.assertEqual(self.workflow.count(value), 1)

    def test_actions_use_only_reviewed_immutable_pins(self) -> None:
        actions = re.findall(r"(?m)^\s*-?\s*uses:\s*([^\s#]+)", self.workflow)
        self.assertEqual(
            actions,
            [
                f"actions/checkout@{CHECKOUT_SHA}",
                f"actions/dependency-review-action@{DEPENDENCY_REVIEW_SHA}",
                f"actions/checkout@{CHECKOUT_SHA}",
                f"actions/setup-python@{SETUP_PYTHON_SHA}",
                f"pypa/gh-action-pip-audit@{PIP_AUDIT_SHA}",
                f"actions/checkout@{CHECKOUT_SHA}",
                f"aquasecurity/trivy-action@{TRIVY_SHA}",
            ],
        )
        for action in actions:
            with self.subTest(action=action):
                self.assertRegex(action, r"^[^@\s]+@[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
