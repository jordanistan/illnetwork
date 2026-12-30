#!/usr/bin/env python3
"""Create a bounded static review or separately hosted production inquiry export."""
import argparse
import html
import shutil
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
FILES = {"index.html", "privacy.html", "assets/site.css", "_headers", "robots.txt", ".nojekyll"}
CSP = "default-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; script-src 'none'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
EMAIL = "jordan.robison@gmail.com"  # Existing public professional inquiry route, not verified inbox receipt.


def render(path, values):
    result = (ROOT / path).read_text(encoding="utf-8")
    for token, value in values.items():
        result = result.replace("{{" + token + "}}", value)
    if "{{" in result or "}}" in result:
        raise ValueError("unresolved template marker")
    return result


def build(mode, output):
    if mode not in {"preview", "production"}:
        raise ValueError("unknown build mode")
    out = Path(output)
    if out.is_symlink() or out.exists():
        raise ValueError("output must be a fresh directory")
    preview = mode == "preview"
    email_url = "mailto:" + EMAIL + "?" + urlencode({"subject": "ILL Network managed AppSec inquiry"})
    banner = '<div class="preview-banner"><strong>DESIGN REVIEW</strong> · No live inquiries, payments or data capture</div>' if preview else ""
    robots = '<meta name="robots" content="noindex,nofollow">' if preview else ""
    contact = (
        '<a class="button button-secondary" href="https://github.com/jordanistan/illnetwork/tree/main/appsec-pilot">Inspect pilot source <span aria-hidden="true">↗</span></a>'
        '<p class="fine-print">This review cannot collect inquiries or payments. The live commercial inquiry path requires verified hosting and operating readiness.</p>'
        if preview else
        f'<a class="button" href="{html.escape(email_url, quote=True)}">Email ILL Network <span aria-hidden="true">↗</span></a>'
        '<p class="fine-print">Opens your email application; you must send your message. No booking or payment is created. Keep credentials and private findings out of email.</p>'
    )
    values = {
        "ROBOTS_META": robots, "PREVIEW_BANNER": banner,
        "NAV_CTA": "Review contact" if preview else "Get in touch",
        "CONTACT_ACTIONS": contact,
        "PRIVACY_INQUIRY": "This educational design review does not expose an inquiry link." if preview else "The contact link opens your own email application; no message is automatically sent.",
    }
    # Render before creating the fresh artifact; only the selected finished files are copied.
    index = render("index.template.html", values)
    privacy = render("privacy.template.html", values)
    out.mkdir(parents=True)
    (out / "assets").mkdir()
    (out / "index.html").write_text(index, encoding="utf-8")
    (out / "privacy.html").write_text(privacy, encoding="utf-8")
    shutil.copyfile(ROOT / "site.css", out / "assets/site.css")
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if preview else "User-agent: *\nAllow: /\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    (out / "_headers").write_text(
        "/*\n"
        f"  Content-Security-Policy: {CSP}\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: geolocation=(), camera=(), microphone=(), payment=()\n"
        "  X-Frame-Options: DENY\n" +
        ("  X-Robots-Tag: noindex, nofollow\n" if preview else ""),
        encoding="utf-8",
    )
    actual = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    if actual != FILES:
        raise RuntimeError("unexpected output artifact")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("preview", "production"), required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(build(args.mode, args.output))
    except ValueError as exc:
        parser.exit(2, f"{exc}\n")
