from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urlsplit, unquote
from build import build, FILES, EMAIL

class Parse(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids=[]; self.urls=[]; self.tags=[]; self.attrs=[]
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.attrs.extend(attrs)
        d=dict(attrs)
        if d.get("id"): self.ids.append(d["id"])
        for key in ("href", "src"):
            if key in d: self.urls.append((tag,d[key]))

class StaticSite(unittest.TestCase):
    def verify(self, root, mode):
        actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
        self.assertEqual(actual, FILES)
        mails=[]
        base=root.resolve()
        for page in sorted(root.rglob("*.html")):
            parser=Parse(page.read_text())
            self.assertEqual(len(parser.ids),len(set(parser.ids)))
            self.assertFalse(set(parser.tags)&{"script","form","iframe","object","embed","input"})
            self.assertFalse(any(key.startswith("on") or key=="style" for key,_ in parser.attrs))
            self.assertIn("Content-Security-Policy",page.read_text())
            for tag,raw in parser.urls:
                url=urlsplit(raw)
                if url.scheme=="mailto":
                    mails.append(raw)
                    self.assertEqual(url.path,EMAIL)
                    self.assertEqual(tag,"a")
                    continue
                self.assertFalse(url.scheme or url.netloc or url.path.startswith("/"),raw)
                target=(page.parent/unquote(url.path)).resolve() if url.path else page.resolve()
                if target.is_dir(): target=target/"index.html"
                self.assertTrue(target.is_relative_to(base) and target.is_file(),raw)
                if url.fragment:
                    self.assertIn(unquote(url.fragment),Parse(target.read_text()).ids)
            print(page.relative_to(root),len(parser.urls),"local or approved links")
        self.assertEqual(len(mails),0 if mode=="preview" else 1)
        main=(root/"index.html").read_text()
        for token in ("ILL APPSEC","SYNTHETIC","$499","$999","HOLD","not yet available for checkout"):
            self.assertIn(token,main)
        for token in ("Illnet Rx","spaceghostkilla.com","curl -fsSL","http://localhost"):
            self.assertNotIn(token,main)
        for legacy_anchor in ("about","scanner","reports","install","status"):
            self.assertIn(legacy_anchor,Parse(main).ids)
        self.assertEqual("DESIGN REVIEW" in main,mode=="preview")
        self.assertIn("frame-ancestors 'none'",(root/"_headers").read_text())
    def test_both_modes_and_all_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            for mode in ("preview","production"):
                root=build(mode,Path(tmp)/mode)
                self.verify(root,mode)
    def test_existing_output_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError): build("preview",tmp)
    def test_public_export_has_no_launch_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=build("preview",Path(tmp)/"test")
            for name in ("LAUNCH_KIT.md","ads.html","ads.css","lead-template.csv","build.py"):
                self.assertFalse(list(root.rglob(name)))

if __name__=="__main__": unittest.main()
