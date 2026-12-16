"""Run with python3 tests/test_legacy_quiz.py (Playwright + Chromium).

Provenance: app/questions.js is a compact index of the SAME 60 P1–P6 and
150 Part 8 self-tests in this repository's original compendium, generated
from _build/data_quizzes.py and _build/data_tem4_50.py, not a new import or
the 专四语法一千题 book. Rebuild with python3 _build/build_legacy_quiz.py.
The test compares every field with the visible card or original click handler.
"""
import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "TEM4与考研英语一熟词僻义词汇全集.html"


def test_legacy_quiz():
    with sync_playwright() as playwright:
        executable = os.environ.get("CHROMIUM_PATH")
        if not executable and not Path(playwright.chromium.executable_path).is_file():
            executable = shutil.which("chromium")
        browser = playwright.chromium.launch(executable_path=executable)
        page = browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        # Route only our local test fixture; no hosted site or credentials.
        page.route("**/*", lambda route: route.fulfill(
            content_type="text/html; charset=utf-8",
            body=LEGACY.read_bytes() if route.request.url.endswith("/book")
            else b'<!doctype html><iframe src="/book" width="360" height="720"></iframe>'
        ))
        page.goto("http://localhost/legacy-test")
        for name in ("questions.js", "legacy-quiz.js"):
            page.add_script_tag(path=str(ROOT / "app" / name))
        page.evaluate("""() => {
          const doc = document.querySelector('iframe').contentDocument;
          window.cards = LegacyQuiz.extract(doc);
          window.events = [];
          window.unsubscribe = LegacyQuiz.onAnswer((q, choice, ok) => {
            events.push([q.id, choice, ok]);
          }, doc);
        }""")
        actual = page.evaluate("cards")
        expected = page.evaluate("legacyQuestions")
        assert len(actual) == len(expected) == len({q["id"] for q in actual}) == 210
        for a, b in zip(actual, expected):
            assert a == b, (a["id"], b["id"], [k for k in a if a[k] != b[k]])

        frame = page.frame_locator("iframe")
        events = []
        for scope, suffix, count in [("main", "", 60), ("tem4-50", "50", 150)]:
            bank = [q for q in expected if q["scope"] == scope]
            assert len(bank) == count
            q = bank[0]
            card = frame.locator(f'[data-qid="{q["id"]}"]')
            wrong = "A" if q["answer"] != "A" else "B"
            option = card.locator(f'[data-opt="{wrong}"] .opt-text')
            option.click()
            events.append([q["id"], wrong, False])
            assert card.locator(".quiz-feedback").is_visible()
            assert "正确 0 题" in frame.locator("#quizScore" + suffix).text_content()
            option.dispatch_event("click")
            assert page.evaluate("events") == events
            frame.locator("#resetQuiz" + suffix).click()
            assert card.locator(".quiz-feedback").is_hidden()
            card.locator(f'[data-opt="{q["answer"]}"]').click()
            events.append([q["id"], q["answer"], True])
            assert page.evaluate("events") == events
            assert "正确 1 题" in frame.locator("#quizScore" + suffix).text_content()

        page.evaluate("unsubscribe()")
        frame.locator("#resetQuiz").click()
        frame.locator('[data-qid="q-P1-1"] .quiz-opt').first.click()
        assert page.evaluate("events") == events
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    test_legacy_quiz()
    print("210 cards match. Both original scopes passed click, reset, retake and detach.")
