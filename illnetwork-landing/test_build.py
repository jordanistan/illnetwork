import importlib.util
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("landing_build", ROOT / "build.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.errors = set(), [], []
        self.h1 = 0
        self.csp = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if "id" in a:
            if a["id"] in self.ids:
                self.errors.append("duplicate ID")
            self.ids.add(a["id"])
        if tag in {"script", "style", "form", "iframe", "object", "embed", "input"}:
            self.errors.append("unexpected active element")
        if "style" in a or any(k.startswith("on") for k in a):
            self.errors.append("inline style or event")
        if tag == "meta" and a.get("http-equiv", "").lower() == "content-security-policy":
            self.csp = a["content"]
        if tag in {"a", "link", "img"} and (ref := a.get("href") or a.get("src")):
            self.links.append((tag, ref))


class BuildTests(unittest.TestCase):
    def identity(self, out):
        actual = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
        self.assertEqual(actual, mod.FILES)
        self.assertIn("frame-ancestors 'none'", (out / "_headers").read_text())
        self.assertNotRegex((out / "assets/site.css").read_text(), r"@import|url\(")
        pages = {}
        for file in out.glob("*.html"):
            page = Page()
            page.feed(file.read_text())
            self.assertEqual(page.h1, 1)
            self.assertEqual(page.errors, [])
            self.assertEqual(page.csp, mod.CSP.replace("; frame-ancestors 'none'", ""))
            pages[file] = page
        for file, page in pages.items():
            for tag, ref in page.links:
                url = urlsplit(ref)
                if url.scheme:
                    self.assertEqual(tag, "a")
                    self.assertIn(url.scheme, {"https", "mailto"})
                    if url.scheme == "https":
                        self.assertIn(url.netloc, {"github.com", "spaceghostkilla.com", "illnet.ai"})
                    continue
                target = file.parent / url.path if url.path else file
                self.assertTrue(target.is_file(), ref)
                if url.fragment:
                    self.assertIn(url.fragment, pages[target].ids)

    def test_preview_boundaries(self):
        with tempfile.TemporaryDirectory() as d:
            out = mod.build("preview", Path(d) / "preview")
            self.identity(out)
            for file in out.glob("*.html"):
                text = file.read_text()
                self.assertIn("DESIGN REVIEW", text)
                self.assertIn("noindex,nofollow", text)
                self.assertNotIn("mailto:", text)
                self.assertNotIn("{{", text)
            self.assertIn("Disallow: /", (out / "robots.txt").read_text())
            self.assertIn("X-Robots-Tag: noindex", (out / "_headers").read_text())

    def test_production_inquiry_only(self):
        with tempfile.TemporaryDirectory() as d:
            out = mod.build("production", Path(d) / "production")
            self.identity(out)
            index = (out / "index.html").read_text()
            self.assertEqual(index.count("mailto:"), 1)
            self.assertIn("mailto:" + mod.EMAIL, index)
            self.assertIn("you must send your message", index)
            self.assertIn("Not yet available to purchase online", index)
            self.assertNotIn("DESIGN REVIEW", index)
            self.assertNotIn("mailto:", (out / "privacy.html").read_text())

    def test_demo_and_release_labels(self):
        template = (ROOT / "index.template.html").read_text()
        for token in ["Synthetic demo", "Fictional sample", "Not a live scan or customer result",
                      "Pilot in development", "Source available", "Future offering"]:
            self.assertIn(token, template)
        self.assertIn('aria-label="One critical, four high, two medium, one low and one unknown finding"', template)

    def test_refuse_existing_and_invalid_mode(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "existing"
            out.mkdir()
            marker = out / "keep"
            marker.write_text("keep")
            with self.assertRaises(ValueError):
                mod.build("preview", out)
            with self.assertRaises(ValueError):
                mod.build("unknown", Path(d) / "invalid")
            self.assertEqual(marker.read_text(), "keep")
            self.assertFalse((Path(d) / "invalid").exists())


if __name__ == "__main__":
    unittest.main()
