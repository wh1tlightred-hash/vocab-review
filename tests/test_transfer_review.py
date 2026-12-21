"""Test the transfer sets, scoped linkback, and score flow at two viewport widths."""
import os
from playwright.sync_api import expect, sync_playwright
from test_workspace import serve

def smoke():
    with serve() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        for w,h in [(375,812),(1440,900)]:
            c = browser.new_context(viewport={"width":w,"height":h})
            c.route("**/*", lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
            page = c.new_page()
            issues = []
            page.on("pageerror",lambda err:issues.append(str(err)))
            page.on("dialog",lambda d:d.accept())
            page.goto(url)
            page.locator('a[href="#review"]').first.click()
            expect(page.get_by_role("heading",name="讲题复盘",exact=True)).to_be_visible()
            cards=page.locator(".transfer-card")
            expect(cards).to_have_count(7)
            assert page.evaluate("TEM4_TRANSFER.sets.map(s => s.notes.length)") == [10, 10, 10, 16, 30, 30, 20]
            assert page.evaluate("TEM4_TRANSFER.questions.length") == 68
            for n, count, drills in [(5, 30, 8), (6, 30, 8), (7, 20, 20)]:
                page.goto(url + f"#review/test-{n}")
                expect(cards).to_have_count(1)
                expect(cards.locator(".point")).to_have_count(count)
                expect(cards.get_by_role("link", name=f"做本套巩固 · {drills} 题")).to_be_visible()
            page.goto(url + "#review/test-5")
            page.locator("#transfer-query").fill("rigid rule")
            expect(cards.locator(".point")).to_have_count(1)
            page.locator("#transfer-query").fill("")
            cards.get_by_role("link", name="做本套巩固 · 8 题", exact=True).click()
            page.get_by_role("button", name="开始练习 · 8 题", exact=False).click()
            new_question = page.locator(".quiz")
            stem = new_question.locator("h2").inner_text()
            current = page.evaluate("(s) => TEM4_TRANSFER.questions.find(q => q.stem === s)", stem)
            assert current["topicId"] == "transfer-test-5"
            new_question.locator(".opt").nth(current["answer"]).click()
            expect(new_question.locator(".option-analysis li")).to_have_count(4)
            expect(new_question.locator(".question-translation")).to_be_visible()
            page.goto(url + "#review")
            search=page.locator("#transfer-query")
            search.fill("consider doing")
            expect(cards).to_have_count(1)
            expect(cards.get_by_role("heading",name="consider doing",exact=True)).to_be_visible()
            page.get_by_role("link",name="Test 4",exact=True).click()
            expect(cards).to_have_count(1)
            expect(cards.locator("summary h2")).to_contain_text("Test 4")
            expect(cards.locator(".point")).to_have_count(16)
            search.fill("surrounding plant cells")
            expect(cards.locator(".point")).to_have_count(1)
            expect(cards.locator(".point")).to_contain_text("不能把后者判成语法错")
            search.fill("")
            page.get_by_role("link",name="做本套巩固 · 8 题",exact=True).click()
            expect(page.locator("#pool")).to_have_value("transfer")
            expect(page.locator("#chapter")).to_have_value("Test 4")
            page.get_by_role("button",name="开始练习 · 8 题",exact=False).click()
            q=page.locator(".quiz")
            expect(q.locator(".question-translation")).to_have_count(0)
            stem=q.locator("h2").inner_text()
            current=page.evaluate("(s)=>TEM4_TRANSFER.questions.find(q=>q.stem===s)",stem)
            assert current["topicId"]=="transfer-test-4"
            q.locator(".opt").nth((current["answer"]+1)%4).click()
            expect(q.locator(".option-analysis li")).to_have_count(4)
            expect(q.locator(".question-translation")).to_be_visible()
            expect(q.get_by_role("link",name="回到本套考点")).to_be_visible()
            page.locator('nav a[href="#wrong"]').click()
            expect(page.locator(".mistake")).to_contain_text(stem)
            page.goto(url+"#review/test-3")
            expect(cards.locator("summary")).to_contain_text("Test 3")
            cards.get_by_role("link",name="非谓语动词").click()
            expect(page.locator("#knowledge-nonfinite[open]")).to_be_visible()
            assert page.locator("html").evaluate("(el)=>el.scrollWidth")<=w
            assert not issues,issues
            c.close()
        browser.close()
    print("Mobile/desktop: notes search, set links, practice, translations, wrong-answer review and grammar links.")

if __name__=="__main__":
    smoke()
