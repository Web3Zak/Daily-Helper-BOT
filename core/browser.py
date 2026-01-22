class Browser:
    @staticmethod
    async def connect(pw, ws_endpoint: str):
        browser = await pw.chromium.connect_over_cdp(ws_endpoint)

        if not browser.contexts:
            raise RuntimeError("No browser contexts found in ADS profile")

        context = browser.contexts[0]
        return browser, context
