#!/usr/bin/env python3
# ============================================================
#  micks_test.py — v16 — Fast + Full Flow
# ============================================================

import os
import json
import time
import asyncio
import httpx
from playwright.async_api import async_playwright

BASKET_URL = "https://www.micksgarage.com/basket/jfkwlhc79wazxwyuhxrp3"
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
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-blink-features=AutomationControlled",
            ],
        )
        ctx = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/139.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 900},
            locale="en-GB",
            timezone_id="Europe/London",
            extra_http_headers={"Accept-Language": "en-GB,en;q=0.9"},
        )

        page = await ctx.new_page()

        async def on_response(resp):
            url = resp.url
            try:
                if "/three_d_secure/lookup" in url:
                    captured["lookup"] = await resp.json()
                if "guestbraintreepostpayment" in url:
                    captured["charge"] = await resp.json()
                    log(f"← charge captured: {captured['charge'].get('Status')}")
            except Exception:
                pass

        page.on("response", on_response)

        # STEP 0: OPEN BASKET
        log("opening basket")
        await page.goto(BASKET_URL, wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(2000)

        # Cookie
        try:
            btn = page.locator('button:has-text("ACCEPT ALL"), button:has-text("Accept All"), button:has-text("Accept")').first
            if await btn.count() > 0:
                await btn.click()
                await page.wait_for_timeout(800)
        except Exception:
            pass

        # STEP 1: SHIPPING → ISLE OF MAN
        log("changing shipping to Isle of Man")
        try:
            change_btn = page.locator('text=Change Shipping Country').first
            if await change_btn.count() > 0:
                await change_btn.click()
                await page.wait_for_timeout(1500)

            # select Isle of Man
            selected = await page.evaluate("""() => {
                for (const s of document.querySelectorAll('select')) {
                    for (const o of s.options) {
                        if (o.text.includes('Isle of Man')) {
                            s.value = o.value;
                            s.dispatchEvent(new Event('change', {bubbles: true}));
                            return true;
                        }
                    }
                }
                return false;
            }""")
            if selected:
                await page.wait_for_timeout(1500)
                log("✓ Isle of Man selected")

            confirm = page.locator('button:has-text("Confirm"), button:has-text("Save"), button:has-text("Update")').first
            if await confirm.count() > 0:
                await confirm.click()
                await page.wait_for_timeout(2000)
        except Exception as e:
            log(f"shipping err: {e}")

        # STEP 2: CHECKOUT → GUEST
        log("clicking Checkout")
        try:
            checkout_btn = page.locator('button:has-text("Checkout"), a:has-text("Checkout"), button:has-text("Secure Checkout")').first
            if await checkout_btn.count() > 0:
                await checkout_btn.click()
        except Exception:
            pass

        await page.wait_for_timeout(2500)

        log("clicking Guest Checkout")
        for sel in ['button:has-text("Guest Checkout")', 'button:has-text("Guest checkout")', 'button:has-text("Continue as Guest")']:
            try:
                btn = page.locator(sel).first
                if await btn.count() > 0:
                    await btn.click()
                    break
            except Exception:
                continue
        await page.wait_for_timeout(3500)

        # STEP 3: FILL FORM
        log("filling form")

        async def fill_by_id(elem_id, value):
            try:
                loc = page.locator(f'#{elem_id}').first
                if await loc.count() > 0:
                    await loc.click()
                    await loc.fill("")
                    await loc.type(value, delay=15)
                    return True
            except Exception:
                pass
            return False

        await fill_by_id('guest-first-name-input', CUSTOMER['first_name'])
        await fill_by_id('guest-last-name-input', CUSTOMER['last_name'])
        await fill_by_id('guest-email-input', CUSTOMER['email'])
        await fill_by_id('guest-confirm-email-input', CUSTOMER['confirm_email'])
        await fill_by_id('guest-phone-input', CUSTOMER['phone'])

        await fill_by_id('delivery-address-1', CUSTOMER['address1'])
        await fill_by_id('delivery-address-2', CUSTOMER['address2'])
        await fill_by_id('delivery-address-3', CUSTOMER['address3'])
        await fill_by_id('delivery-town', CUSTOMER['town'])
        await fill_by_id('delivery-county', CUSTOMER['county'])
        await fill_by_id('delivery-post-code', CUSTOMER['postcode'])

        # Country -> Isle of Man
        try:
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
        except Exception:
            pass

        # STEP 4: CLICK CARD
        log("clicking Card")
        card_clicked = False
        for sel in [
            'input[type="radio"][value*="Card" i]',
            'input[type="radio"][id*="card" i]',
        ]:
            try:
                radio = page.locator(sel).first
                if await radio.count() > 0:
                    await radio.check(force=True)
                    card_clicked = True
                    break
            except Exception:
                continue

        if not card_clicked:
            try:
                labels = page.locator('label')
                cnt = await labels.count()
                for i in range(cnt):
                    lb = labels.nth(i)
                    txt = (await lb.inner_text() or "").strip().lower()
                    if txt == "card" or (txt.startswith("card") and "google" not in txt and "paypal" not in txt):
                        await lb.click()
                        card_clicked = True
                        break
            except Exception:
                pass

        if not card_clicked:
            try:
                await page.locator('text=Pay with card').first.click()
                card_clicked = True
            except Exception:
                pass

        log(f"✓ card clicked: {card_clicked}")
        await page.wait_for_timeout(3000)

        # STEP 5: FILL CARD (iframe)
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
                    except Exception:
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
                except Exception:
                    continue
            log(f"⚠ {label} not found")
            return False

        await fill_anywhere([
            '[id^="bt-number-before-"]',
            'input[name*="cardNumber" i]',
            'input[placeholder*="Card Number" i]',
            'input[id*="cardNumber" i]',
            'input[autocomplete*="cc-number" i]',
        ], cc, "CardNumber")

        await fill_anywhere([
            '[id^="bt-expirationDate-before-"]',
            'input[name*="expiration" i]',
            'input[placeholder*="Expiration" i]',
            'input[id*="expiration" i]',
            'input[autocomplete*="cc-exp" i]',
        ], exp, "Expiration")

        await fill_anywhere([
            '[id^="bt-cvv-before-"]',
            'input[name*="cvv" i]',
            'input[placeholder*="CVV" i]',
            'input[id*="cvv" i]',
            'input[autocomplete*="cc-csc" i]',
        ], cvv, "CVV")

        await page.wait_for_timeout(1500)

        # STEP 6: PLACE ORDER
        log("clicking Place Order")
        try:
            place_btn = page.locator('#cardSubmission, button:has-text("Place Order"), button:has-text("PLACE ORDER")').first
            if await place_btn.count() > 0:
                await place_btn.scroll_into_view_if_needed()
                await place_btn.click()
                log("✓ Place Order clicked")
        except Exception as e:
            log(f"place order err: {e}")

        # STEP 7: POLL
        log("polling...")
        for i in range(12):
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
            "token": charge.get("PaymentMethodToken"),
            "url": page.url[:200],
        }
        log(f"FINAL: {json.dumps(summary, indent=2)}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
