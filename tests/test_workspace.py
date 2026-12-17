"""Owner workspace UI smoke test. No production project or account is contacted."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def serve():
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=ROOT)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()


def smoke():
    with serve() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        for width, height in [(390, 844), (1440, 900)]:
            context = browser.new_context(viewport={"width": width, "height": height})
            context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(url) else route.abort())
            page = context.new_page()
            page.on("dialog", lambda dialog: dialog.accept())
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(url)
            expect(page.get_by_role("heading", name="今日学习")).to_be_visible()
            page.locator('[data-act=theme]').click()
            assert page.locator('html').get_attribute('data-theme') == 'dark'
            page.locator('[data-act=quick]').click()
            expect(page.locator('.quiz .opt')).to_have_count(4)
            q_count = page.evaluate("legacyQuestions.length")
            assert q_count == 210
            assert page.evaluate("TEM4_GRAMMAR.questions.length") == 75
            assert page.evaluate("TEM4_SUPPLEMENT.pack.questions.length") == 21
            # Pick an actual wrong option based on data, rather than depending on the shuffled position.
            stem = page.locator(".quiz h2").inner_text()
            n = page.evaluate("""stem => {
              const q = [...legacyQuestions, ...TEM4_GRAMMAR.questions, ...TEM4_SUPPLEMENT.pack.questions, ...TEM4_WORD_PRACTICE.questions, ...TEM4_TRANSFER.questions].find(q => q.stem === stem);
              return ((typeof q.answer === 'number' ? q.answer : 'ABCD'.indexOf(q.answer)) + 1) % 4;
            }""", stem)
            page.locator(f'[data-act=pick][data-id="{n}"]').click()
            expect(page.locator(".feedback")).to_contain_text("回答错误")
            page.locator("nav a[href='#wrong']").click()
            expect(page.locator(".mistake")).to_contain_text(stem)
            page.locator("[data-act=retry]").click()
            expect(page.locator(".quiz h2")).to_have_text(stem)
            page.locator("[data-act=close]").click()
            page.locator("#pool").select_option("grammar")
            page.get_by_text("专项训练", exact=True).click()
            page.get_by_text("交卷批改", exact=True).click()
            page.locator("[data-act=begin]").click()
            page.locator(".quiz .opt").first.click()
            expect(page.locator(".feedback")).to_have_count(0)
            page.get_by_role("button", name="交卷", exact=True).click()
            expect(page.locator(".feedback")).to_be_visible()
            page.locator("nav a[href='#home']").click()
            page.locator('a[href="#train/index"]').click()
            expect(page.get_by_role("heading", name="专四资料页码索引")).to_be_visible()
            expect(page.locator(".reference tbody tr")).to_have_count(66)
            page.locator("#book-query").fill("第 25 套")
            expect(page.locator(".reference tbody tr")).to_have_count(1)
            expect(page.locator(".reference tbody tr")).to_contain_text("223")
            expect(page.locator(".reference tbody tr")).to_contain_text("224")
            page.locator("#book-query").fill("PDF 223")
            expect(page.locator(".reference tbody tr")).to_contain_text("第 25 套")
            page.locator("#book-query").fill("反意疑问句")
            page.locator("#book-filter").select_option("sets")
            expect(page.locator(".reference tbody tr")).to_have_count(0)
            page.locator("#book-filter").select_option("all")
            expect(page.locator(".reference tbody tr")).to_have_count(1)
            page.locator('a[href="#train/supplement/book-tag-questions"]').click()
            expect(page.locator("#pool")).to_have_value("supplement")
            expect(page.locator("#chapter")).to_have_value("反意疑问句")
            expect(page.locator("[data-act=begin]")).to_contain_text("1 题")
            page.get_by_text("即时反馈", exact=True).click()
            page.locator("[data-act=begin]").click()
            page.locator(".quiz .opt").first.click()
            expect(page.locator(".quiz .feedback")).to_be_visible()
            expect(page.get_by_text("逐项详解", exact=True)).to_be_visible()
            expect(page.get_by_text("反意疑问句 · 知识点", exact=True)).to_be_visible()
            page.locator("nav a[href='#words']").click()
            expect(page.frame_locator("#words").locator(".word-card")).to_have_count(524, timeout=20000)
            page.locator("nav a[href='#me']").click()
            configured = bool(page.locator('script[src="app/auth.js"]').get_attribute('data-url'))
            expect(page.locator('input[type=password]')).to_have_count(int(configured))
            if configured:
                assert page.evaluate('TEM4Auth.status().owner') is False
            assert not errors, errors
            context.close()
        browser.close()
    print("Desktop and mobile: home, theme, instant wrong-answer workflow, delayed marking, legacy cards, fail-closed login.")


if __name__ == "__main__":
    smoke()
