"""Knowledge is browseable without starting a drill or authenticating."""
import os

from playwright.sync_api import expect, sync_playwright

from test_workspace import serve


def smoke():
    with serve() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        for width, height in [(390, 844), (1440, 900)]:
            context = browser.new_context(viewport={"width": width, "height": height})
            context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(url) else route.abort())
            page = context.new_page()
            failures = []
            page.on("pageerror", lambda exc: failures.append(str(exc)))
            page.goto(url)
            page.get_by_role("link", name="语法专项", exact=False).click()
            expect(page).to_have_url(url + "#knowledge")
            expect(page.get_by_role("heading", name="专四语法知识库")).to_be_visible()
            cards = page.locator(".knowledge-card")
            expect(cards).to_have_count(16)
            # A keyboard-only chapter expansion makes its explanatory text readable.
            summary = cards.first.locator("summary")
            initial_id = cards.first.get_attribute("id")
            summary.focus()
            summary.press("Enter")
            expect(cards.first.locator(".point")).not_to_have_count(0)
            expect(cards.first.locator(".point").first).to_be_visible()
            assert page.locator(".quiz").count() == 0
            expect(page.get_by_role("link", name="回到首页")).to_be_visible()
            query = page.get_by_role("searchbox", name="搜索专题、考点、英文结构或 PDF 页码")
            query.fill("as much as")
            expect(cards).to_have_count(1)
            expect(cards.first.locator(".point h3").first).to_contain_text("as much as")
            expect(cards.first.locator(".point h3").first).to_be_visible()
            expect(cards.first.locator(".point").first).to_contain_text("多达")
            cards.first.locator(".more-points>summary").click()
            expect(cards.first.get_by_role("heading", name="not so much A as B / more A than B")).to_be_visible()
            expect(cards.first.get_by_role("heading", name="倍数比较×三种句型")).to_be_visible()
            query.fill("hardly")
            assert cards.count() < 16
            assert cards.count() > 0
            expect(query).to_be_focused()
            query.fill("PDF 60")
            expect(cards).to_have_count(1)
            expect(cards.first.locator("summary")).to_contain_text("非谓语动词")
            query.fill("PDF 93")
            expect(cards).to_have_count(1)
            expect(cards.first.locator("summary")).to_contain_text("反意疑问")
            expect(cards.first.locator(".point-example").first).to_be_visible()
            query.fill("unmatchable-not-a-topic")
            expect(cards).to_have_count(0)
            expect(page.locator("#knowledge-count")).to_contain_text("找到 0 个专题")
            page.get_by_role("button", name="反意疑问句", exact=True).click()
            main_card = page.locator(".knowledge-card").filter(has_text="反意疑问句").first
            condition = page.locator('a[href="#train/supplement/book-tag-questions"]')
            if not condition.is_visible():
                main_card.locator(':scope > summary').click()
            condition.first.click()
            expect(page.locator("#pool")).to_have_value("supplement")
            expect(page.locator("#chapter")).to_have_value("反意疑问句")
            expect(page.get_by_role("button", name="开始练习 · 1 题")).to_be_visible()
            page.get_by_role("link", name="语法知识库", exact=True).click()
            page.get_by_role("link", name="回到首页").click()
            expect(page.get_by_role("heading", name="今日学习")).to_be_visible()
            page.goto(url + "#" + initial_id.replace("knowledge-", "knowledge/", 1))
            expect(page.locator("#" + initial_id + "[open]")).to_have_count(1)
            assert page.locator("html").evaluate("el => el.scrollWidth") <= width
            assert not failures, failures
            context.close()
        browser.close()
    print("Desktop and mobile: direct knowledge entrance, keyboard expansion, page and keyword search, scoped drill link, deep links.")


if __name__ == "__main__":
    smoke()
