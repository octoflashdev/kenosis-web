#!/usr/bin/env python3
"""Keep the shared footer block identical on every page.

GitHub Pages has no server-side includes, so the footer markup is committed
into each page. This script owns the single source of truth for the legal
line and the footer links: edit footer_block() here, run the script, and CI
rejects any page that drifts from it.

Usage:
    python3 .github/ci/sync_footer.py           # rewrite every page
    python3 .github/ci/sync_footer.py --check   # fail if any page differs
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BLOG_FEED = "https://www.kenosis-ai.com/blog/feed.xml"
CHANGELOG_FEED = "https://www.kenosis-ai.com/changelog-feed.xml"

PLAY_ICON = (
    '<svg class="footer-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
    '<path d="M3,20.5V3.5C3,2.91 3.34,2.39 3.84,2.15L13.69,12L3.84,21.85C3.34,21.6 3,21.09 '
    "3,20.5M16.81,15.12L6.05,21.34L14.54,12.85L16.81,15.12M20.16,10.81C21.11,11.4 21.11,12.6 "
    "20.16,13.19L17.89,14.5L15.38,12L17.89,9.5L20.16,10.81M6.05,2.66L16.81,8.88L14.54,11.15L"
    '6.05,2.66Z"/></svg>'
)

FORUM_ICON = (
    '<svg class="footer-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
    '<path d="M21,6H19V15H6V17A1,1 0 0,0 7,18H18L22,22V7A1,1 0 0,0 21,6M17,12V3A1,1 0 0,0 '
    "16,2H3A1,1 0 0,0 2,3V17L6,13H16A1,1 0 0,0 17,12Z\"/></svg>"
)

RSS_ICON = (
    '<svg class="footer-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
    '<path d="M6.503 20.752c0 1.794-1.456 3.248-3.251 3.248-1.796 0-3.252-1.454-3.252-3.248 '
    "0-1.794 1.456-3.248 3.252-3.248 1.795 0 3.251 1.454 3.251 3.248z"
    "m-6.503-12.572v4.811c6.05.062 10.96 4.966 11.022 11.009h4.817"
    "c-.062-8.71-7.118-15.758-15.839-15.82z"
    "m0-3.368c10.58.046 19.152 8.594 19.183 19.188h4.817"
    'c-.03-13.231-10.755-23.954-24-24v4.812z"/></svg>'
)


def footer_block(rss_href: str, rss_label: str, privacy_link: bool) -> str:
    privacy = ""
    if privacy_link:
        privacy = (
            ' ·\n'
            '        <a href="https://www.kenosis-ai.com/privacy.html">Privacy policy</a>'
        )
    return f"""      <p>
        Kenosis AI, the fully offline AI assistant. The bundled LLMs are distributed under
        Google's <a href="https://ai.google.dev/gemma/terms">Gemma Terms of Use</a> and the
        <a href="https://www.apache.org/licenses/LICENSE-2.0">Apache-2.0 license</a> (MiniCPM).
        You may also import your own GGUF model when it fits your phone's memory.
      </p>
      <p class="footer-social">
        <a href="https://play.google.com/store/apps/details?id=hr.exel.kenosis_ai&utm_source=website" title="Google Play" aria-label="Google Play">
          {PLAY_ICON}Google Play</a> ·
        <a href="https://github.com/octoflashdev/kenosis-web/discussions" title="Forum" aria-label="Community forum on GitHub Discussions">
          {FORUM_ICON}Community forum</a> ·
        <a href="https://www.kenosis-ai.com/blog/">Blog</a> ·
        <a href="https://www.kenosis-ai.com/keep-in-touch.html">Keep in touch</a> ·
        <a href="{rss_href}" title="RSS feed" aria-label="{rss_label}">{RSS_ICON}RSS</a> ·
        <a href="https://www.kenosis-ai.com/changelog.html">What's new</a> ·
        <a href="#" id="bug-report-link">Report a bug</a>{privacy}
      </p>"""


FOOTER_RE = re.compile(r'<footer class="footer">.*?</footer>', re.S)
LEGAL_AND_LINKS_RE = re.compile(
    r'(?P<indent>[ \t]*)<p>\s*Kenosis AI, the fully offline AI assistant\..*?</p>\s*'
    r'<p class="footer-(?:social|links)">.*?</p>',
    re.S,
)
SOCIAL_ONLY_RE = re.compile(
    r'(?P<indent>[ \t]*)<p class="footer-(?:social|links)">.*?</p>',
    re.S,
)


def config_for(path: Path) -> tuple[str, str, bool]:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "changelog.html":
        return CHANGELOG_FEED, "Changelog RSS feed", True
    if rel == "privacy.html":
        return BLOG_FEED, "Blog RSS feed", False
    return BLOG_FEED, "Blog RSS feed", True


def sync_page(path: Path, check: bool) -> bool:
    text = path.read_text(encoding="utf-8")
    footer_match = FOOTER_RE.search(text)
    if not footer_match:
        print(f"FAIL {path.relative_to(ROOT)}: no <footer class=\"footer\">")
        return False

    footer = footer_match.group(0)
    if 'class="brand-icon"' not in footer:
        print(f"FAIL {path.relative_to(ROOT)}: footer is missing the brand icon")
        return False
    if '<div class="footer-links">' not in footer:
        print(f"FAIL {path.relative_to(ROOT)}: footer is missing the footer-links wrapper")
        return False

    rss_href, rss_label, privacy_link = config_for(path)
    expected = footer_block(rss_href, rss_label, privacy_link)

    if LEGAL_AND_LINKS_RE.search(footer):
        new_footer = LEGAL_AND_LINKS_RE.sub(lambda _: expected, footer, count=1)
    elif SOCIAL_ONLY_RE.search(footer):
        new_footer = SOCIAL_ONLY_RE.sub(lambda _: expected, footer, count=1)
    else:
        print(f"FAIL {path.relative_to(ROOT)}: no legal/social footer block")
        return False

    if len(LEGAL_AND_LINKS_RE.findall(new_footer)) != 1:
        print(f"FAIL {path.relative_to(ROOT)}: expected exactly one shared footer block")
        return False

    rel = path.relative_to(ROOT)
    if check:
        if new_footer != footer:
            print(f"DRIFT {rel}")
            return False
        print(f"OK {rel}")
        return True

    if new_footer == footer:
        print(f"unchanged {rel}")
        return True

    path.write_text(
        text[: footer_match.start()] + new_footer + text[footer_match.end() :],
        encoding="utf-8",
    )
    print(f"updated {rel}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="report drift and exit non-zero instead of rewriting files",
    )
    args = parser.parse_args()

    pages = sorted(
        p
        for p in ROOT.rglob("*.html")
        if ".git" not in p.parts and '<footer class="footer">' in p.read_text(encoding="utf-8")
    )
    if not pages:
        print("FAIL: no pages with a site footer found")
        return 1

    ok = True
    for path in pages:
        if not sync_page(path, args.check):
            ok = False

    if not ok and args.check:
        print("\nFooter drift found. Run: python3 .github/ci/sync_footer.py")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
