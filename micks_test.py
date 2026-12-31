#!/usr/bin/env python3
# ============================================================
#  micks_test.py — v25 — Final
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

        # STEP 1: CLEAR BASKET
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

        # STEP 2: SEARCH VIA ITEM CODE + extract product link
        log("searching via searchresults")
        product_href = None
        search_urls = [
            "https://www.micksgarage.com/en-gb/searchresults?q=3605076",
            "https://www.micksgarage.com/en-gb/searchresults?q=Gripster+Skins+Thick+Orange+Nitrile+Gloves",
            "https://www.micksgarage.com/en-gb/search?q=Gripster+Skins+Thick+Orange+Nitrile+Gloves",
        ]
        for url in search_urls:
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=90000)
                try:
                    await page.wait_for_load_state("networkidle", timeout=20000)
                except:
                    pass
                await page.wait_for_timeout(3000)
                try:
                    await page.wait_for_selector('a[href*="/p/"], a[href*="gripster" i], a[href*="3605076"]', timeout=10000)
                except:
                    pass
                href = await page.evaluate("""() => {
                    const sels = [
                        'a[href*="3605076"]',
                        'a[href*="gripster" i]',
                        'a[href*="/p/"]',
                        'a[href*="/product/"]',
                    ];
                    for (const s of sels) {
                        const el = document.querySelector(s);
                        if (el && el.href) return el.href;
                    }
                    for (const a of document.querySelectorAll('a')) {
                        if (a.textContent && a.textContent.toLowerCase().includes('gripster') && a.href) {
                            return a.href;
                        }
                    }
                    return null;
                }""")
                if href:
                    product_href = href
                    log(f"✓ product href from {url}: {href}")
                    break
                else:
                    log(f"⚠ no product link in {url}")
            except Exception as e:
                log(f"search url err: {url} — {e}")

        if not product_href:
            log("❌ no product link found — abort")
            await browser.close()
            return

        # STEP 3: GO TO PRODUCT
        log("opening product page")
        try:
            await page.goto(product_href, wait_until="domcontentloaded", timeout=90000)
            await page.wait_for_timeout(3000)
            log(f"✓ title: {await page.title()}")
        except Exception as e:
            log(f"product page err: {e}")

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

        await page.wait_for_timeout(4000)
        await page.screenshot(path="card_clicked.png", full_page=True)

        # STEP 9: WAIT FOR BRAINTREE IFRAME + FILL
        log("filling card")
        try:
            await page.wait_for_selector('iframe[src*="braintree"], iframe[name*="braintree"]', timeout=15000)
            log("✓ braintree iframe visible")
        except:
            log("⚠ no braintree iframe yet — continuing")

        cc, mm, yy, cvv = CARD.split("|")
        exp = f"{mm}/{yy[-2:]}"

        async def fill_in_braintree(prefixes, value, label):
            try:
                fl = page.frame_locator('iframe[src*="braintree"], iframe[name*="braintree"]')
                for pref in prefixes:
                    try:
                        el = fl.locator(f'[id^="{pref}"]').first
                        if await el.count() > 0:
                            await el.click(timeout=1500)
                            await el.fill("")
                            await el.type(value, delay=25)
                            log(f"✓ {label} (braintree frame_locator, {pref})")
                            return True
                    except:
                        continue
            except:
                pass
            for frame in page.frames:
                for pref in prefixes:
                    try:
                        el = frame.locator(f'[id^="{pref}"]').first
                        if await el.count() > 0:
                            await el.click(timeout=1500)
                            await el.fill("")
                            await el.type(value, delay=25)
                            log(f"✓ {label} (frame: {frame.url[:50]})")
                            return True
                    except:
                        continue
            for pref in prefixes:
                try:
                    el = page.locator(f'[id^="{pref}"]').first
                    if await el.count() > 0:
                        await el.click(timeout=1500)
                        await el.fill("")
                        await el.type(value, delay=25)
                        log(f"✓ {label} (main)")
                        return True
                except:
                    continue
            log(f"⚠ {label} not found")
            return False

        await fill_in_braintree(["bt-number-before-", "bt-number-after-"], cc, "CardNumber")
        await fill_in_braintree(["bt-expirationDate-before-", "bt-expirationDate-after-"], exp, "Expiration")
        await fill_in_braintree(["bt-cvv-before-", "bt-cvv-after-"], cvv, "CVV")

        await page.wait_for_timeout(2000)
        await page.screenshot(path="card_filled.png", full_page=True)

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

        # استنى 5 ثواني بعد الـ charge
        log("waiting 5s after charge...")
        await page.wait_for_timeout(5000)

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
