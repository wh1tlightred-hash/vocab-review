"""Lexical practice answers remain hidden until grading, then explain all choices."""
import os
from playwright.sync_api import expect, sync_playwright
from test_workspace import serve

def smoke():
    with serve() as url, sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        for w,h in [(375, 812),(1440,900)]:
            c=browser.new_context(viewport={"width":w,"height":h})
            c.route("**/*",lambda route:route.continue_() if route.request.url.startswith(url) else route.abort())
            page=c.new_page()
            issues=[]
            page.on("pageerror",lambda error:issues.append(str(error)))
            page.on("dialog",lambda d:d.accept())
            page.goto(url)
            page.get_by_role("link",name="专四词汇辨析 · 新题").click()
            expect(page.locator("#pool")).to_have_value("vocab-practice")
            expect(page.locator("#pool option:checked")).to_contain_text("66 题")
            page.get_by_text("交卷批改",exact=True).click()
            page.get_by_role("button",name="开始练习 · 10 题").click()
            q=page.locator(".quiz")
            q.locator(".opt").first.click()
            expect(q.locator(".option-analysis")).to_have_count(0)
            expect(q.locator(".question-translation")).to_have_count(0)
            page.get_by_role("button",name="交卷",exact=True).click()
            expect(q.locator(".option-analysis li")).to_have_count(4)
            expect(q.locator(".option-analysis li").first).to_be_visible()
            expect(q.locator(".option-analysis li").filter(has_text="（正解）")).to_have_count(1)
            expect(q.locator(".question-translation")).to_be_visible()
            assert page.locator("html").evaluate("(el)=>el.scrollWidth")<=w
            page.goto(url+"#train/tem4-50")
            expect(page.locator("#pool")).to_have_value("tem4-50")
            page.get_by_text("即时反馈",exact=True).click()
            page.get_by_role("button",name="开始练习 · 10 题").click()
            stem=q.locator("h2").inner_text()
            question=page.evaluate("(stem) => legacyQuestions.find(q => q.stem === stem)",stem)
            q.locator(".opt").first.click()
            expect(q.locator(".option-analysis li")).to_have_count(4)
            expect(q.locator(".question-translation")).to_be_visible()
            page.get_by_role("button",name="在词库中查看原题").click()
            frame=page.frame_locator("#words")
            original=frame.locator(f'[data-qid="{question["id"]}"]')
            expect(original.locator(".lexical-explanation")).to_be_hidden()
            original.locator(".quiz-opt").nth(1).click()
            expect(original.locator(".lexical-explanation li")).to_have_count(4)
            expect(original.locator(".lexical-explanation li").first).to_be_visible()
            expect(original.locator(".lexical-explanation")).to_contain_text("整句翻译")
            assert not issues,issues
            c.close()
        browser.close()
    print("Mobile and desktop: new bank, delayed/instant A–D feedback, translation and original vocab quiz.")

if __name__=="__main__":
    smoke()
