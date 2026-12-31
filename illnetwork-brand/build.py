#!/usr/bin/env python3
"""Allowlisted static export; preview has no outreach; production requires owner staging."""
from pathlib import Path
import argparse
import shutil

ROOT = Path(__file__).resolve().parent.parent
FILES = {"index.html", "illnetwork-brand/site.css", "reports/index.html", "robots.txt", "_headers", ".nojekyll"}
CSP = "default-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; script-src 'none'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
EMAIL = "jordan.robison@gmail.com"

def build(mode, output):
    if mode not in ("preview", "production"):
        raise ValueError("unsupported mode")
    out = Path(output)
    if out.exists() or out.is_symlink():
        raise ValueError("output must be a fresh directory")
    index = (ROOT / "index.html").read_text()
    reports = (ROOT / "reports/index.html").read_text()
    if mode == "production":
        index = index.replace('<meta name="robots" content="noindex,nofollow">', "")
        index = index.replace('<div class="review-strip">DESIGN REVIEW &nbsp; / &nbsp; Pilot in development • no live inquiries or checkout</div>', "")
        before, rest = index.split("<!-- CONTACT_START -->", 1)
        _, after = rest.split("<!-- CONTACT_END -->", 1)
        index = before + f'<a class="btn contact-btn" href="mailto:{EMAIL}?subject=ILL%20AppSec%20pilot%20inquiry">Email ILL Network <span aria-hidden="true">↗</span></a><p class="contact-note">Opens your email application. No message is sent automatically. No booking, payment, credentials or private findings are requested.</p>' + after
    out.mkdir(parents=True)
    for name, value in [("index.html", index), ("reports/index.html", reports)]:
        dest = out / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_text(value, encoding="utf-8")
    (out / "illnetwork-brand").mkdir()
    shutil.copyfile(ROOT / "illnetwork-brand/site.css", out / "illnetwork-brand/site.css")
    (out / "robots.txt").write_text("User-agent: *\n" + ("Disallow: /\n" if mode == "preview" else "Allow: /\n"))
    (out / ".nojekyll").touch()
    (out / "_headers").write_text("/*\n  Content-Security-Policy: " + CSP + "\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: DENY\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()\n" + ("  X-Robots-Tag: noindex, nofollow\n" if mode == "preview" else ""))
    actual = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    if actual != FILES:
        raise ValueError("unexpected artifact")
    return out

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=["preview", "production"])
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(build(args.mode, args.output))
