import json
import asyncio
from playwright.async_api import async_playwright

from core.account import Account
from core.ads_manager import ADSClient
from core.browser import Browser
from core.logger import setup_logger, log

from projects.pipworld_runner import run as pipworld_run
from projects.trex_runner import run as trex_run


PROJECTS = {
    "pipworld": pipworld_run,
    "trex": trex_run,
}


async def run_account(account: Account, ads: ADSClient, pw):
    log("system", account.name, "Starting profile")

    browser = None
    context = None
    page = None

    try:
        ws = await ads.start_profile(account.id)

        browser, context = await Browser.connect(pw, ws)
        page = await context.new_page()

        for project, enabled in account.projects.items():
            if not enabled:
                continue

            runner = PROJECTS.get(project)
            if not runner:
                continue

            try:
                await runner(account, page)
            except Exception as e:
                log(project, account.name, f"ERROR: {e}")

    except Exception as e:
        log("system", account.name, f"FATAL ERROR: {e}")

    finally:
        try:
            if page:
                await page.close()
        except Exception:
            pass

        try:
            if context:
                await context.close()
        except Exception:
            pass

        try:
            if browser:
                await browser.close()
        except Exception:
            pass

        try:
            await ads.stop_profile(account.id)
        except Exception:
            pass

        log("system", account.name, "Profile finished")


async def main():
    setup_logger()

    with open("accounts.json", "r", encoding="utf-8") as f:
        raw_accounts = json.load(f)

    accounts = [Account(a) for a in raw_accounts]

    ads = ADSClient()

    async with async_playwright() as pw:
        try:
            for account in accounts:
                await run_account(account, ads, pw)
        finally:
            await ads.close()


if __name__ == "__main__":
    asyncio.run(main())
