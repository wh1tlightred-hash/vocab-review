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

from playwright.sync_api import sync_playwright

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
          doc.querySelectorAll('.ve-panel').length===1356""")
        frame=page.frames[1]
        frame.locator("#searchInput").fill("an exceedingly rare non-match")
        assert not page.evaluate("index.goTo('nonexistent')")
        assert page.evaluate("index.goTo('Charge')")
        card=frame.locator(".ve-focus")
        assert card.is_visible()
        card.locator(".ve-panel > summary").click()
        card.get_by_text("收费：", exact=False).first.wait_for(state="visible")
        assert "£8" in card.inner_text()
        task=card.locator(".ve-panel details").first
        assert not task.locator("p").is_visible()
        task.locator("summary").click()
        assert task.locator("p").is_visible()
        # Even a term without a handwritten note has a bilingual retrieval task.
        assert page.evaluate("index.goTo('bear in mind')")
        card.locator(".ve-panel > summary").click()
        card.locator(".ve-panel details").first.wait_for(state="visible")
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", metavar="PATH")
    test_vocab(parser.parse_args().export)
