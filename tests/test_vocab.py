"""Check the real compendium at a mobile width; optional --export PATH saves the complete index.

Needs Playwright and Chromium. No network, remote account or personal data involved.
The summary counts existence of fields, never semantic correctness. Collocations,
definitions and IPA are optional for phrase rows in the source. 'exam' refers only
to editorial additions, not legacy word senses. IDs use stable part/group/headword
keys and intentionally ignore display order.
"""
import argparse
import json
import os
from pathlib import Path
import shutil

from playwright.sync_api import expect, sync_playwright

from test_workspace import serve

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "TEM4与考研英语一熟词僻义词汇全集.html"


def test_vocab(export=None):
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or shutil.which("chromium"))
        page = browser.new_page(viewport={"width": 390, "height": 850})
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.route("**/*", lambda r: r.fulfill(
            content_type="text/html; charset=utf-8",
            body=BOOK.read_bytes() if r.request.url.endswith("/book")
            else b'<!doctype html><iframe src="/book" width="360" height="720"></iframe>'))
        page.goto("http://localhost/test")
        page.add_script_tag(path=str(ROOT / "app" / "vocab.js"))
        page.evaluate("""() => {
          window.doc = document.querySelector('iframe').contentDocument;
          window.index = VocabExam.mount(doc);
        }""")
        summary = page.evaluate("index.summary")
        print(json.dumps(summary, ensure_ascii=False))
        assert summary["count"] == 1356 and summary["distinct"] == 1230
        assert summary["authoredWords"] >= 54 and not summary["unmatchedNotes"]
        assert [a["count"] for a in summary["byPart"].values()] == [100,137,120,152,78,175,394,200]
        assert summary["covered"]["examples"] == summary["covered"]["gloss"] == 1356
        assert page.evaluate("""VocabExam.mount(doc) === index && index.byId.size === 1356 &&
          index.entries.every(e => e.related.every(id=>index.byId.get(id).related.includes(e.id))) &&
          doc.querySelectorAll('.ve-panel').length===index.entries.filter(e=>e.related.length||e.questionIds.length).length""")
        frame=page.frames[1]
        frame.locator("#searchInput").fill("an exceedingly rare non-match")
        assert not page.evaluate("index.goTo('nonexistent')")
        assert page.evaluate("index.goTo('Charge')")
        card=frame.locator(".ve-focus")
        assert card.is_visible()
        assert "charge" in card.inner_text().lower()
        assert page.evaluate("index.byWord.get('charge').some(e=>e.senses.some(s=>s.example&&s.translation))")
        expect(frame.get_by_text("应试辨析", exact=False)).to_have_count(0)
        expect(frame.get_by_text("例句自测", exact=False)).to_have_count(0)
        assert page.evaluate("index.goTo('bear in mind')")
        assert "bear in mind" in card.inner_text().lower()
        assert frame.locator(".quiz-card").count() == 210
        assert page.evaluate("index.goTo('adverse')")
        card.locator(".ve-panel > summary").click()
        previous = card.get_attribute("data-vocab-id")
        card.get_by_text("同词 ·", exact=False).first.click()
        assert previous != card.get_attribute("data-vocab-id")
        assert page.evaluate("index.byWord.get('arise')[0].exam.usage.includes('arisen')")
        assert not errors, errors
        if export:
            data = page.evaluate("({schemaVersion:1,summary:index.summary,entries:index.entries})")
            Path(export).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        browser.close()


def test_word_menu():
    with serve() as url, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or shutil.which("chromium"))
        context = browser.new_context(viewport={"width": 390, "height": 850}, has_touch=True, is_mobile=True)
        context.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(url)
        page.locator('nav a[href="#words"]').click()
        frame = page.frame_locator("#words")
        toggle = frame.locator(".word-menu-toggle")
        search = frame.get_by_role("searchbox", name="搜索词库")
        tools = frame.locator("#word-menu-tools")
        filters = frame.locator("#word-menu-filters")
        expect(toggle).to_have_attribute("aria-expanded", "false")
        expect(search).to_be_visible()
        expect(tools).to_be_hidden()
        expect(filters).to_be_hidden()
        expect(frame.locator("#toggleSidebar")).to_be_visible()
        header = frame.locator(".topbar")
        assert header.bounding_box()["height"] < 62
        toggle.tap()
        expect(toggle).to_have_attribute("aria-expanded", "true")
        expect(frame.locator("#reciteToggle")).to_be_visible()
        expect(filters).to_be_visible()
        assert header.bounding_box()["height"] > 62
        toggle.tap()
        expect(toggle).to_have_attribute("aria-expanded", "false")
        expect(filters).to_be_hidden()
        search.fill("discharge")
        expect(frame.locator('.word-card[data-search^="discharge"]:not(.hidden-item)').first).to_be_visible()
        assert frame.locator("html").evaluate("e => e.scrollWidth <= e.clientWidth")
        page.set_viewport_size({"width": 1280, "height": 900})
        expect(toggle).to_be_hidden()
        expect(frame.locator("#reciteToggle")).to_be_visible()
        expect(filters).to_be_visible()
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", metavar="PATH")
    test_vocab(parser.parse_args().export)
    test_word_menu()
