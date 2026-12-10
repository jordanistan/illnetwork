#!/usr/bin/env python3
"""Fail-closed policy tests for the central domain security workflow."""

from pathlib import Path
import re
import unittest


CHECKOUT_SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"
GITLEAKS_SHA = "e0c47f4f8be36e29cdc102c57e68cb5cbf0e8d1e"
ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/portfolio-security.yml"
EXPECTED_WORKFLOW = """name: Domain studio security
on:
  pull_request:
    branches: [main]
    paths: ['portfolio/**', '.github/workflows/portfolio-*.yml']
  push:
    branches: [main]
    paths: ['portfolio/**', '.github/workflows/portfolio-*.yml']
  workflow_dispatch:
  schedule:
    - cron: '41 1 * * 2'
permissions:
  contents: read
jobs:
  secrets:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          fetch-depth: 0
          persist-credentials: false
      - name: Scan repository history for secrets
        uses: gitleaks/gitleaks-action@e0c47f4f8be36e29cdc102c57e68cb5cbf0e8d1e # v3.0.0
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          GITLEAKS_ENABLE_COMMENTS: 'false'
          GITLEAKS_ENABLE_UPLOAD_ARTIFACT: 'false'
"""


class PortfolioSecurityWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text()

    def test_complete_workflow_contract_is_exact(self) -> None:
        self.assertEqual(WORKFLOW.read_bytes(), EXPECTED_WORKFLOW.encode("utf-8"))

    def test_trusted_triggers_paths_and_permissions_are_exact(self) -> None:
        self.assertIn("pull_request:\n    branches: [main]", self.workflow)
        self.assertIn("push:\n    branches: [main]", self.workflow)
        self.assertIn("workflow_dispatch:", self.workflow)
        self.assertIn("schedule:\n    - cron: '41 1 * * 2'", self.workflow)
        self.assertNotIn("pull_request_target", self.workflow)
        path_filter = "paths: ['portfolio/**', '.github/workflows/portfolio-*.yml']"
        self.assertEqual(self.workflow.count(path_filter), 2)
        self.assertEqual(self.workflow.count("permissions:\n  contents: read"), 1)
        self.assertNotIn("write", self.workflow)

    def test_secret_scan_job_is_full_history_and_bounded(self) -> None:
        self.assertEqual(self.workflow.count("\n  secrets:\n"), 1)
        self.assertEqual(self.workflow.count("runs-on: ubuntu-latest"), 1)
        self.assertEqual(self.workflow.count("timeout-minutes: 10"), 1)
        self.assertEqual(self.workflow.count("fetch-depth: 0"), 1)
        self.assertEqual(self.workflow.count("persist-credentials: false"), 1)
        self.assertEqual(
            self.workflow.count("GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}"), 1
        )
        self.assertEqual(
            self.workflow.count("GITLEAKS_ENABLE_COMMENTS: 'false'"), 1
        )
        self.assertEqual(
            self.workflow.count("GITLEAKS_ENABLE_UPLOAD_ARTIFACT: 'false'"), 1
        )

    def test_actions_use_only_reviewed_immutable_pins(self) -> None:
        actions = re.findall(r"(?m)^\s*-?\s*uses:\s*([^\s#]+)", self.workflow)
        self.assertEqual(
            actions,
            [
                f"actions/checkout@{CHECKOUT_SHA}",
                f"gitleaks/gitleaks-action@{GITLEAKS_SHA}",
            ],
        )
        for action in actions:
            with self.subTest(action=action):
                self.assertRegex(action, r"^[^@\s]+@[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
