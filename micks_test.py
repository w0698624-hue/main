#!/usr/bin/env python3
# ============================================================
#  micks_test.py — v21 — Final
# ============================================================

import json
import asyncio
from playwright.async_api import async_playwright

MICKS_URL = "https://www.micksgarage.com"
BASKET_URL = "https://www.micksgarage.com/en-gb/basket"
CARD = "5104040287872188|12|2027|951"

CUSTOMER = {
    "first_name": "Wafa",
    "last_name": "Bro",
    "email": "wafabro680@gmail.com",
    "confirm_email": "wafabro680@gmail.com",
    "phone": "2013887682",
    "address1": "W45",
    "address2": "W35",
    "address3": "W45",
    "town": "Carifnia",
    "county": "W45",
    "postcode": "W45 E56",
}

captured = {"charge": None, "lookup": None}

def log(msg):
    print(f"[MICKS] {msg}", flush=True)

async def main():
    log("start")
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage", "--disable-blink-features=AutomationControlled"],
        )
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 900},
            locale="en-GB",
            timezone_id="Europe/London",
        )
        page = await ctx.new_page()

        async def on_response(resp):
            try:
                if "/three_d_secure/lookup" in resp.url:
                    captured["lookup"] = await resp.json()
                    log(f"← 3DS lookup: {resp.status}")
                if "guestbraintreepostpayment" in resp.url:
                    captured["charge"] = await resp.json()
                    log(f"← charge: {resp.status} | status={captured['charge'].get('Status')}")
            except Exception:
                pass
        page.on("response", on_response)

        # STEP 0: OPEN HOME + COOKIE
        log("opening micksgarage.com")
        await page.goto(MICKS_URL, wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(2000)

        try:
            btn = page.locator('button:has-text("ACCEPT ALL"), button:has-text("Accept All"), button:has-text("Accept")').first
            if await btn.count() > 0:
                await btn.click()
                await page.wait_for_timeout(500)
        except:
            pass

        # STEP 1: CLEAR BASKET (لو فيه حاجة قديمة)
        log("checking basket")
        try:
            await page.goto(BASKET_URL, wait_until="domcontentloaded", timeout=90000)
            await page.wait_for_timeout(2000)
            for _ in range(5):
                rm = page.locator('button[aria-label*="remove" i], button[class*="remove" i], button:has-text("Remove")').first
                if await rm.count() > 0:
                    try:
                        await rm.click(timeout=2000)
                        await page.wait_for_timeout(1500)
                    except:
                        break
                else:
                    break
        except:
            pass

        # STEP 2: SEARCH VIA INPUT (نفس اللي شغال)
        log("searching Gripster Gloves")
        try:
            await page.goto(MICKS_URL, wait_until="domcontentloaded", timeout=90000)
            await page.wait_for_timeout(1500)
            search = page.locator('#searchInputPlaceholder, input[name="search"], input[type="search"], input[placeholder*="Search" i]').first
            await search.wait_for(state="attached", timeout=10000)
            # فعّل الـ input لو disabled
            await page.evaluate("""(el) => {
                if (el) { el.disabled = false; el.removeAttribute('disabled'); el.readOnly = false; }
            }""", await search.element_handle())
            await search.click(force=True)
            await search.fill("Gripster Skins Thick Orange Nitrile Gloves")
            await search.press("Enter")
            await page.wait_for_timeout(4000)
            log("✓ search submitted")
        except Exception as e:
            log(f"search err: {e}")

        # STEP 3: OPEN PRODUCT
        log("opening Gripster product")
        product_opened = False
        for sel in [
            'a:has-text("Gripster Skins Thick Orange Nitrile Gloves")',
            'a:has-text("Gripster")',
            'a[href*="gripster" i]',
            'a[href*="3605076"]',
        ]:
            try:
                p = page.locator(sel).first
                if await p.count() > 0:
                    await p.click()
                    await page.wait_for_timeout(2500)
                    product_opened = True
                    log(f"✓ product opened via {sel}")
                    break
            except:
                continue

        if not product_opened:
            log("❌ product not found")
            await browser.close()
            return

        # STEP 4: ADD TO BASKET
        log("adding to basket")
        for sel in [
            'button:has-text("Add to Basket")',
            'button:has-text("Add to Cart")',
            'button:has-text("Add to bag")',
            'button:has-text("Add")',
        ]:
            try:
                btn = page.locator(sel).first
                if await btn.count() > 0:
                    txt = (await btn.inner_text() or "").lower()
                    if "wishlist" in txt or "favourite" in txt:
                        continue
                    await btn.scroll_into_view_if_needed()
                    await btn.click()
                    await page.wait_for_timeout(2500)
                    log(f"✓ added via {sel}")
                    break
            except:
                continue

        # STEP 5: BASKET → ISLE OF MAN
        log("going to basket")
        await page.goto(BASKET_URL, wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(2000)

        log("changing shipping to Isle of Man")
        try:
            chg = page.locator('text=Change Shipping Country').first
            if await chg.count() > 0:
                await chg.click()
                await page.wait_for_timeout(1000)
            await page.evaluate("""() => {
                for (const s of document.querySelectorAll('select')) {
                    for (const o of s.options) {
                        if (o.text.includes('Isle of Man')) {
                            s.value = o.value;
                            s.dispatchEvent(new Event('change', {bubbles: true}));
                        }
                    }
                }
            }""")
            await page.wait_for_timeout(1000)
            confirm = page.locator('button:has-text("Confirm"), button:has-text("Save")').first
            if await confirm.count() > 0:
                await confirm.click()
                await page.wait_for_timeout(2000)
        except Exception as e:
            log(f"shipping err: {e}")

        # STEP 6: CHECKOUT → GUEST
        log("clicking Checkout")
        try:
            await page.locator('button:has-text("Checkout"), a:has-text("Checkout"), button:has-text("Secure Checkout")').first.click()
        except:
            pass
        await page.wait_for_timeout(2000)

        log("clicking Guest Checkout")
        for sel in ['button:has-text("Guest Checkout")', 'button:has-text("Guest checkout")', 'button:has-text("Continue as Guest")']:
            try:
                await page.locator(sel).first.click(timeout=2000)
                break
            except:
                continue
        await page.wait_for_timeout(3000)

        # STEP 7: FILL FORM
        log("filling form")
        id_map = {
            "first_name": '#guest-first-name-input',
            "last_name": '#guest-last-name-input',
            "email": '#guest-email-input',
            "confirm_email": '#guest-confirm-email-input',
            "phone": '#guest-phone-input',
            "address1": '#delivery-address-1',
            "address2": '#delivery-address-2',
            "address3": '#delivery-address-3',
            "town": '#delivery-town',
            "county": '#delivery-county',
            "postcode": '#delivery-post-code',
        }
        for key, sel in id_map.items():
            try:
                loc = page.locator(sel).first
                if await loc.count() > 0:
                    await loc.click()
                    await loc.fill("")
                    await loc.type(CUSTOMER[key], delay=15)
            except:
                pass

        # Country → Isle of Man
        await page.evaluate("""() => {
            for (const s of document.querySelectorAll('select')) {
                for (const o of s.options) {
                    if (o.text.includes('Isle of Man')) {
                        s.value = o.value;
                        s.dispatchEvent(new Event('change', {bubbles: true}));
                    }
                }
            }
        }""")
        await page.wait_for_timeout(500)

        # STEP 8: CLICK CARD
        log("clicking Card")
        try:
            await page.locator('.braintree-option__card').first.click(timeout=5000)
            log("✓ Card clicked")
        except Exception as e:
            log(f"⚠ card click err: {e}")

        await page.wait_for_timeout(3000)
        await page.screenshot(path="card_clicked.png", full_page=True)

        # STEP 9: FILL CARD
        log("filling card")
        cc, mm, yy, cvv = CARD.split("|")
        exp = f"{mm}/{yy[-2:]}"

        async def fill_anywhere(selectors, value, label):
            for frame in page.frames:
                for sel in selectors:
                    try:
                        el = frame.locator(sel).first
                        if await el.count() > 0:
                            await el.click(timeout=1000)
                            await el.fill("")
                            await el.type(value, delay=20)
                            log(f"✓ {label} (frame)")
                            return True
                    except:
                        continue
            for sel in selectors:
                try:
                    el = page.locator(sel).first
                    if await el.count() > 0:
                        await el.click(timeout=1000)
                        await el.fill("")
                        await el.type(value, delay=20)
                        log(f"✓ {label} (main)")
                        return True
                except:
                    continue
            log(f"⚠ {label} not found")
            return False

        await fill_anywhere([
            '[id^="bt-number-before-"]',
            'input[name*="cardNumber" i]',
            'input[placeholder*="Card Number" i]',
        ], cc, "CardNumber")

        await fill_anywhere([
            '[id^="bt-expirationDate-before-"]',
            'input[name*="expiration" i]',
            'input[placeholder*="Expiration" i]',
        ], exp, "Expiration")

        await fill_anywhere([
            '[id^="bt-cvv-before-"]',
            'input[name*="cvv" i]',
            'input[placeholder*="CVV" i]',
        ], cvv, "CVV")

        await page.wait_for_timeout(1000)

        # STEP 10: PLACE ORDER
        log("clicking Place Order")
        try:
            await page.locator('#cardSubmission, button:has-text("Place Order")').first.click()
            log("✓ Place Order clicked")
        except Exception as e:
            log(f"place order err: {e}")

        # STEP 11: POLL
        log("polling...")
        for _ in range(15):
            await page.wait_for_timeout(2000)
            if captured["charge"]:
                break

        charge = captured["charge"] or {}
        err = charge.get("ErrorDetails") or {}
        summary = {
            "status": charge.get("Status"),
            "error_code": err.get("ErrorCode"),
            "error_message": err.get("ErrorMessage"),
            "transaction_id": charge.get("TransactionID"),
            "order_id": charge.get("OrderID"),
            "amount": charge.get("Amount"),
        }
        log(f"FINAL: {json.dumps(summary, indent=2)}")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
