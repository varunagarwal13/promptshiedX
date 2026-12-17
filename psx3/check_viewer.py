"""Offline smoke test solely for the local, generated results table."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from .fetch import OUT, STORE, require


def check(path):
    require(path.resolve() in ((OUT/"TABLES.html").resolve(), (STORE/"tmp/portal/TABLES.html").resolve()),
            "Only the generated Phase 3 viewer")
    with sync_playwright() as owner:
        exe = next((f for f in ("C:/Program Files/Google/Chrome/Application/chrome.exe",
                                "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
                    if Path(f).exists()), None)
        browser = owner.chromium.launch(executable_path=exe, headless=True, chromium_sandbox=True)
        try:
            context = browser.new_context(offline=True, service_workers="block", locale="en-US",
                                          viewport={"width": 1440, "height": 920})
            page = context.new_page()
            page.route("**/*", lambda r: r.abort())
            errors = []
            page.on("pageerror", lambda e: errors.append(type(e).__name__+": "+str(e)))
            page.set_default_timeout(5000)
            page.set_content(path.read_text("utf8"), wait_until="domcontentloaded", timeout=30000)
            require(not errors, "Viewer load error "+str(errors[:2]))
            page.locator("#body tr").first.wait_for()
            n = 0
            for key in page.locator("#which option").evaluate_all("nodes => nodes.map(t => t.value)"):
                page.select_option("#which", value=key)
                require(page.locator("#body tr").count(), "Empty table " + key)
                page.locator("#heads button").first.click()
                page.check("#all")
                require(page.locator("#heads th").count() > 4, "Hidden details")
                page.uncheck("#all")
                n += 1
            page.select_option("#which", value="strata")
            page.select_option("#panel", value="Split")
            page.select_option("#axis", value="drop")
            page.select_option("#method", value="fused")
            require(page.locator("#body tr").count() >= 1, "Sensitivity filter")
            page.click("#reset")
            require(page.locator("#body tr").count() == 9, "Direct comparison")
            for width in (1440, 390):
                page.set_viewport_size({"width": width, "height": 900})
                require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
                        "Viewport overflow")
                folder = STORE/"tmp"/"viewer"
                folder.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(folder/f"{width}.png"))
            require(not errors, "Viewer error "+str(errors[:2]))
            print("Verified", n, "tables and two responsive layouts, offline", browser.version)
        finally:
            browser.close()


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--fixture", action="store_true")
    check((STORE/"tmp/portal" if cli.parse_args().fixture else OUT)/"TABLES.html")
