from playwright.async_api import TimeoutError
from core.logger import log


TREX_URL = "https://www.trex.xyz/portal/quest"


LOGIN_TEXT = "New to T-rex?"
CHECK_IN_TEXT = "Check in"
ASSETS_CHECK_IN_XPATH = (
    "/html/body/div[2]/div[2]/div/div[2]/div/div[2]/div/"
    "div/div[1]/div[2]/div[2]/div/div[2]/div[2]/button[2]"
)
TOTAL_POINTS_XPATH = (
    "/html/body/div[2]/div[2]/div/div[2]/div/div[2]/div/"
    "div/div[2]/div/div/div[3]/div[2]/span"
)

# HELPERS

async def try_click_check_in(page, account) -> bool:
    btn = page.locator("button", has_text=CHECK_IN_TEXT).first

    try:
        await btn.wait_for(timeout=5000)
    except TimeoutError:
        log("trex", account.name, "Check in button not found")
        return False

    if await btn.is_disabled():
        log("trex", account.name, "Check in button is disabled")
        return False

    await btn.click()
    log("trex", account.name, "Check in clicked")
    return True


async def try_click_assets(page, account) -> bool:
    try:
        btn = await page.wait_for_selector(
            f"xpath={ASSETS_CHECK_IN_XPATH}",
            timeout=5000
        )
    except TimeoutError:
        log("trex", account.name, "Assets Check-in button not found")
        return False

    if await btn.is_disabled():
        log("trex", account.name, "Assets Check-in button is disabled")
        return False

    await btn.click()
    log("trex", account.name, "Assets Check-in clicked")
    return True


async def read_total_points(page, account):
    """
    Read and log Total Points in any case (success or failure)
    """
    try:
        el = await page.wait_for_selector(
            f"xpath={TOTAL_POINTS_XPATH}",
            timeout=5000
        )
        points = (await el.inner_text()).strip()
        log("trex", account.name, f"Total points: {points}")
    except TimeoutError:
        log("trex", account.name, "Total points not available")


# RUNNER

async def run(account, page):
    log("trex", account.name, "Start project")

    await page.goto(TREX_URL, wait_until="domcontentloaded")

    # allow SPA hydration
    await page.wait_for_timeout(2000)

    # LOGIN CHECK
    try:
        await page.wait_for_selector(f"text={LOGIN_TEXT}", timeout=3000)
        log("trex", account.name, "Login required, skipping project")

        # even if login required → still try to read points
        await read_total_points(page, account)
        log("trex", account.name, "Project finished (login required)")
        return
    except TimeoutError:
        pass

    # CHECK IN 
    check_in_clicked = await try_click_check_in(page, account)
    if not check_in_clicked:
        log("trex", account.name, "Check in skipped, trying Assets Check-in")

    # ASSETS CHECK-IN 
    assets_clicked = await try_click_assets(page, account)
    if not assets_clicked:
        log("trex", account.name, "Assets Check-in unavailable")

        await read_total_points(page, account)
        log("trex", account.name, "Project finished (assets unavailable)")
        return

    # VERIFICATION FAILED (ETH REQUIRED)
    eth_required = False
    try:
        await page.wait_for_selector("text=Verification failed.", timeout=4000)
        log("trex", account.name, "ETH balance required")
        eth_required = True
    except TimeoutError:
        pass

    # TOTAL POINTS 
    await read_total_points(page, account)

    # FINAL STATUS
    if eth_required:
        log("trex", account.name, "Project finished (failed: no ETH)")
    else:
        log("trex", account.name, "Project finished (success)")
