#!/usr/bin/env python3
"""Fail-closed policy tests for the central 14-domain Pages workflow."""

from pathlib import Path
import re
import unittest


CHECKOUT_SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"
UPLOAD_PAGES_SHA = "184611a949513b20f61dfa428290541c8711cfdf"
DEPLOY_PAGES_SHA = "368f82528645a54fb793d4d04e342629a3f51346"
ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/portfolio-pages.yml"
EXPECTED_WORKFLOW = """name: Domain studio checks and Pages preview
on:
  pull_request:
    branches: [main]
    paths: ['portfolio/**', '.github/portfolio/**', '.github/agents/**', '.github/workflows/portfolio-*.yml', 'AGENTS.md']
  push:
    branches: [main]
    paths: ['portfolio/**', '.github/portfolio/**', '.github/agents/**', '.github/workflows/portfolio-*.yml', 'AGENTS.md']
  workflow_dispatch:
  schedule:
    - cron: '17 1 * * *'
permissions:
  contents: read
concurrency:
  group: portfolio-${{ github.ref }}
  cancel-in-progress: false
jobs:
  validate:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false
      - name: Release boundaries
        run: python3 -m unittest discover -s portfolio -p 'test_*.py' -v
      - name: JavaScript syntax
        run: node --check portfolio/assets/site.js
      - name: Build exact review artifact
        run: python3 portfolio/build.py --mode preview --output _portfolio-preview
      - name: Local links, CSP, and artifact isolation
        run: python3 portfolio/check.py _portfolio-preview
      - name: Validate production exports separately
        run: |
          python3 - <<'PY'
          import json, subprocess
          from pathlib import Path
          config=json.loads(Path('portfolio/sites.json').read_text())
          for site in config['sites'] + config['aliases']:
              output=f"_production/{site['domain']}"
              subprocess.run(['python3','portfolio/build.py','--mode','production','--domain',site['domain'],'--output',output],check=True)
              subprocess.run(['python3','portfolio/check.py',output,'--domain',site['domain']],check=True)
          PY
      - name: Upload only the review artifact
        uses: actions/upload-pages-artifact@184611a949513b20f61dfa428290541c8711cfdf # v5.0.1
        with:
          path: _portfolio-preview
  deploy:
    if: github.event_name == 'push' || github.event_name == 'workflow_dispatch'
    needs: validate
    permissions:
      contents: read
      pages: write
      id-token: write
    runs-on: ubuntu-latest
    timeout-minutes: 10
    environment:
      name: github-pages
      url: ${{ steps.deploy.outputs.page_url }}
    steps:
      - name: Deploy educational review
        id: deploy
        uses: actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346 # v5
"""


class PortfolioPagesWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text()

    def test_complete_workflow_contract_is_exact(self) -> None:
        self.assertEqual(WORKFLOW.read_bytes(), EXPECTED_WORKFLOW.encode("utf-8"))

    def test_triggers_permissions_concurrency_and_timeouts_are_bounded(self) -> None:
        self.assertIn("pull_request:\n    branches: [main]", self.workflow)
        self.assertIn("push:\n    branches: [main]", self.workflow)
        self.assertIn("workflow_dispatch:", self.workflow)
        self.assertIn("schedule:\n    - cron: '17 1 * * *'", self.workflow)
        self.assertNotIn("pull_request_target", self.workflow)
        path_filter = "paths: ['portfolio/**', '.github/portfolio/**', '.github/agents/**', '.github/workflows/portfolio-*.yml', 'AGENTS.md']"
        self.assertEqual(self.workflow.count(path_filter), 2)
        self.assertEqual(self.workflow.count("permissions:\n  contents: read"), 1)
        self.assertIn("group: portfolio-${{ github.ref }}", self.workflow)
        self.assertIn("cancel-in-progress: false", self.workflow)
        self.assertEqual(self.workflow.count("timeout-minutes: 10"), 2)

    def test_validation_keeps_preview_and_production_exports_separate(self) -> None:
        validate = self.workflow.split("\n  validate:\n", 1)[1].split(
            "\n  deploy:\n", 1
        )[0]
        for command in (
            "python3 -m unittest discover -s portfolio -p 'test_*.py' -v",
            "node --check portfolio/assets/site.js",
            "python3 portfolio/build.py --mode preview --output _portfolio-preview",
            "python3 portfolio/check.py _portfolio-preview",
        ):
            with self.subTest(command=command):
                self.assertEqual(validate.count(command), 1)
        self.assertIn("config['sites'] + config['aliases']", validate)
        self.assertIn("'--mode','production'", validate)
        self.assertIn("output=f\"_production/{site['domain']}\"", validate)
        self.assertEqual(validate.count("path: _portfolio-preview"), 1)
        self.assertNotIn("path: _production", validate)

    def test_deploy_is_trusted_and_has_only_pages_permissions(self) -> None:
        deploy = self.workflow.split("\n  deploy:\n", 1)[1]
        self.assertIn(
            "if: github.event_name == 'push' || github.event_name == 'workflow_dispatch'",
            deploy,
        )
        self.assertIn("needs: validate", deploy)
        self.assertIn("contents: read", deploy)
        self.assertIn("pages: write", deploy)
        self.assertIn("id-token: write", deploy)
        self.assertIn("name: github-pages", deploy)
        self.assertIn("url: ${{ steps.deploy.outputs.page_url }}", deploy)
        self.assertIn("name: Deploy educational review", deploy)

    def test_actions_use_only_reviewed_immutable_pins(self) -> None:
        actions = re.findall(r"(?m)^\s*-?\s*uses:\s*([^\s#]+)", self.workflow)
        self.assertEqual(
            actions,
            [
                f"actions/checkout@{CHECKOUT_SHA}",
                f"actions/upload-pages-artifact@{UPLOAD_PAGES_SHA}",
                f"actions/deploy-pages@{DEPLOY_PAGES_SHA}",
            ],
        )
        self.assertEqual(self.workflow.count("persist-credentials: false"), 1)
        for action in actions:
            with self.subTest(action=action):
                self.assertRegex(action, r"^[^@\s]+@[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
