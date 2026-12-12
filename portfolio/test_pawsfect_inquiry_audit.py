#!/usr/bin/env python3
"""Offline tests for the fixed Pawsfect public inquiry handoff."""

from pathlib import Path
import re
import unittest

from portfolio.pawsfect_inquiry_audit import (
    APPROVED_RECIPIENT,
    InquiryAuditError,
    PROHIBITED,
    REQUIRED,
    verify_bundle,
)


CHECKOUT_SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"
ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/pawsfect-inquiry-audit.yml"
EXPECTED_WORKFLOW = """name: Pawsfect inquiry handoff audit

on:
  pull_request:
    branches: [main]
    paths:
      - 'portfolio/pawsfect_inquiry_audit.py'
      - 'portfolio/test_pawsfect_inquiry_audit.py'
      - 'portfolio/pawsfect_public_audit.py'
      - '.github/portfolio/pawsfect-inquiry/**'
      - '.github/workflows/pawsfect-inquiry-audit.yml'
  push:
    branches: [main]
    paths:
      - 'portfolio/pawsfect_inquiry_audit.py'
      - 'portfolio/test_pawsfect_inquiry_audit.py'
      - 'portfolio/pawsfect_public_audit.py'
      - '.github/portfolio/pawsfect-inquiry/**'
      - '.github/workflows/pawsfect-inquiry-audit.yml'
  schedule:
    - cron: '17 15 * * 5'
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: pawsfect-inquiry-audit-${{ github.ref }}
  cancel-in-progress: true

jobs:
  validate:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Check out without persisted credentials
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false
      - name: Run offline inquiry tests
        run: python3 -m unittest portfolio.test_pawsfect_inquiry_audit -v

  live:
    if: (github.event_name == 'schedule' || github.event_name == 'workflow_dispatch') && github.ref == 'refs/heads/main'
    needs: validate
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Check out without persisted credentials
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false
          ref: ${{ github.sha }}
      - name: Audit the fixed public inquiry handoff
        run: python3 -m portfolio.pawsfect_inquiry_audit
"""


def safe_bundle() -> bytes:
    text = ";".join(REQUIRED) + ";john@example.com;" + ";".join(
        f"mailto:{APPROVED_RECIPIENT}?subject=test" for _ in range(3)
    )
    return text.encode()


class InquiryBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text()

    def test_reviewed_handoff_passes(self) -> None:
        self.assertEqual(len(verify_bundle(safe_bundle())), 64)

    def test_every_required_boundary_is_required(self) -> None:
        text = safe_bundle().decode()
        for marker in REQUIRED:
            with self.subTest(marker=marker), self.assertRaises(InquiryAuditError):
                verify_bundle(text.replace(marker, "").encode())

    def test_every_prohibited_marker_is_rejected(self) -> None:
        for marker in PROHIBITED:
            with self.subTest(marker=marker), self.assertRaises(InquiryAuditError):
                verify_bundle(safe_bundle() + marker.encode())

    def test_recipient_drift_and_extra_email_are_rejected(self) -> None:
        source = safe_bundle().decode()
        for changed in (
            source.replace(APPROVED_RECIPIENT, "other@example.com"),
            source + ";support@example.com",
            ";".join(REQUIRED) + f";john@example.com;mailto:{APPROVED_RECIPIENT}",
        ):
            with self.subTest(changed=changed), self.assertRaises(InquiryAuditError):
                verify_bundle(changed.encode())

    def test_invalid_utf8_is_rejected(self) -> None:
        with self.assertRaises(InquiryAuditError):
            verify_bundle(b"\xff")

    def test_complete_workflow_contract_is_exact(self) -> None:
        self.assertEqual(WORKFLOW.read_bytes(), EXPECTED_WORKFLOW.encode("utf-8"))

    def test_workflow_triggers_paths_permissions_and_concurrency_are_exact(self) -> None:
        self.assertIn("pull_request:\n    branches: [main]", self.workflow)
        self.assertIn("push:\n    branches: [main]", self.workflow)
        self.assertIn("schedule:\n    - cron: '17 15 * * 5'", self.workflow)
        self.assertIn("workflow_dispatch:", self.workflow)
        path_block = """    paths:
      - 'portfolio/pawsfect_inquiry_audit.py'
      - 'portfolio/test_pawsfect_inquiry_audit.py'
      - 'portfolio/pawsfect_public_audit.py'
      - '.github/portfolio/pawsfect-inquiry/**'
      - '.github/workflows/pawsfect-inquiry-audit.yml'"""
        self.assertEqual(self.workflow.count(path_block), 2)
        self.assertEqual(self.workflow.count("permissions:\n  contents: read"), 1)
        self.assertIn("group: pawsfect-inquiry-audit-${{ github.ref }}", self.workflow)
        self.assertIn("cancel-in-progress: true", self.workflow)
        self.assertNotIn("pull_request_target", self.workflow)
        self.assertNotIn("secrets.", self.workflow)
        self.assertNotIn("write", self.workflow)

    def test_offline_and_live_jobs_are_bounded_and_ordered(self) -> None:
        self.assertEqual(self.workflow.count("\n  validate:\n"), 1)
        self.assertEqual(self.workflow.count("\n  live:\n"), 1)
        self.assertLess(self.workflow.index("\n  validate:\n"), self.workflow.index("\n  live:\n"))
        self.assertEqual(self.workflow.count("runs-on: ubuntu-latest"), 2)
        self.assertEqual(self.workflow.count("timeout-minutes: 10"), 2)
        self.assertEqual(self.workflow.count("persist-credentials: false"), 2)
        self.assertIn("needs: validate", self.workflow)
        self.assertEqual(
            self.workflow.count(
                "run: python3 -m unittest portfolio.test_pawsfect_inquiry_audit -v"
            ),
            1,
        )

    def test_live_audit_is_guarded_and_bound_to_triggering_sha(self) -> None:
        live = self.workflow.split("\n  live:\n", 1)[1]
        self.assertIn(
            "if: (github.event_name == 'schedule' || github.event_name == 'workflow_dispatch') && github.ref == 'refs/heads/main'",
            live,
        )
        self.assertEqual(live.count("ref: ${{ github.sha }}"), 1)
        self.assertEqual(
            live.count("run: python3 -m portfolio.pawsfect_inquiry_audit"), 1
        )

    def test_actions_use_only_the_reviewed_immutable_pin(self) -> None:
        actions = re.findall(r"(?m)^\s*-?\s*uses:\s*([^\s#]+)", self.workflow)
        self.assertEqual(
            actions,
            [f"actions/checkout@{CHECKOUT_SHA}", f"actions/checkout@{CHECKOUT_SHA}"],
        )
        for action in actions:
            with self.subTest(action=action):
                self.assertRegex(action, r"^[^@\s]+@[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
