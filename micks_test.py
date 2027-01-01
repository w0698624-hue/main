#!/usr/bin/env python3
# ============================================================
#  proxy_test.py — test proxies against micksgarage basket
# ============================================================

import asyncio
import time
import json
import re
from playwright.async_api import async_playwright

TEST_URL = "https://www.micksgarage.com/basket/jfkwlhc79wazxwyuhxrp3"
TIMEOUT_MS = 30000

RAW = """
ro-buk.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
pl-tor.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
103.204.108.142:12345:naveed:Qwerty_123ABC
ph-man.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
196.244.48.26:12345:naveed:Qwerty_123ABC
pt-lis.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
rs-bel.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
jp-tok.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
ee-tal.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
nz-auc.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
be-bru.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
au-per.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
ca-mon.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
de-fra.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
ca-tor.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
de-ber.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
it-mil.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
hk-hon.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
my-kua.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
mx-mex.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
md-chi.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
nl-ams.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
se-kis.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
kr-seo.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
ch-zur.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
se-got.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
tw-tai.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
175.29.133.8:5433:799JRELTBPAE:F7BQ7D3EQSQA
fr-par.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
http://naveed:Qwerty_123ABC@196.244.48.126:12345
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@au-syd.pvdata.host:8080
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@au-mel.pvdata.host:8080
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@au-bri.pvdata.host:8080
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@th-ban.pvdata.host:8080
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@dk-cop.pvdata.host:8080
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@se-sto.pvdata.host:8080
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@ie-dub.pvdata.host:8080
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@il-tel.pvdata.host:8080
http://g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2@lt-sia.pvdata.host:8080
http://37.187.109.70:10111
http://200.59.191.27:999
lv1.cactussstp.com:3129:hughmuir2:lisamarie11
br1.cactussstp.com:81:uncpjndo:w77Ebc0h2A
lv1.cactussstp.com:3129:bvmbsmie:shibby2511
lv1.cactussstp.com:3129:yefprelf:dr2gsmab
br1.cactussstp.com:3129:bvmbsmie:shibby2511
lv1.cactussstp.com:81:yefprelf:dr2gsmab
lv1.cactussstp.com:8080:hughmuir2:lisamarie11
lv1.cactussstp.com:8080:bvmbsmie:shibby2511
lv1.cactussstp.com:81:hughmuir2:lisamarie11
br1.cactussstp.com:3129:yefprelf:dr2gsmab
lv1.cactussstp.com:81:bvmbsmie:shibby2511
br1.cactussstp.com:8080:bvmbsmie:shibby2511
br1.cactussstp.com:81:yefprelf:dr2gsmab
br1.cactussstp.com:81:hughmuir2:lisamarie11
lv1.cactussstp.com:81:uncpjndo:w77Ebc0h2A
br1.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
br1.cactussstp.com:8080:yefprelf:dr2gsmab
lv1.cactussstp.com:8080:yefprelf:dr2gsmab
br1.cactussstp.com:3129:hughmuir2:lisamarie11
br1.cactussstp.com:81:bvmbsmie:shibby2511
lv1.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
br1.cactussstp.com:8080:hughmuir2:lisamarie11
br1.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
hk1.cactussstp.com:81:hughmuir2:lisamarie11
hk1.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
hk1.cactussstp.com:81:uncpjndo:w77Ebc0h2A
hk1.cactussstp.com:3129:bvmbsmie:shibby2511
hk1.cactussstp.com:3129:yefprelf:dr2gsmab
hk1.cactussstp.com:81:bvmbsmie:shibby2511
hk1.cactussstp.com:8080:hughmuir2:lisamarie11
hk1.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
hk1.cactussstp.com:81:yefprelf:dr2gsmab
hk1.cactussstp.com:3129:hughmuir2:lisamarie11
hk1.cactussstp.com:8080:yefprelf:dr2gsmab
hk1.cactussstp.com:8080:bvmbsmie:shibby2511
nl3.cactussstp.com:3129:hughmuir2:lisamarie11
nl3.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
nl3.cactussstp.com:8080:bvmbsmie:shibby2511
nl3.cactussstp.com:3129:bvmbsmie:shibby2511
nl3.cactussstp.com:81:bvmbsmie:shibby2511
nl3.cactussstp.com:81:hughmuir2:lisamarie11
nl3.cactussstp.com:81:yefprelf:dr2gsmab
nl3.cactussstp.com:81:uncpjndo:w77Ebc0h2A
nl3.cactussstp.com:8080:yefprelf:dr2gsmab
nl3.cactussstp.com:3129:yefprelf:dr2gsmab
nl3.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
nl3.cactussstp.com:8080:hughmuir2:lisamarie11
de1.cactussstp.com:81:bvmbsmie:shibby2511
de1.cactussstp.com:3129:bvmbsmie:shibby2511
de1.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
de1.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
de1.cactussstp.com:81:uncpjndo:w77Ebc0h2A
de1.cactussstp.com:3129:hughmuir2:lisamarie11
de1.cactussstp.com:81:hughmuir2:lisamarie11
de1.cactussstp.com:8080:bvmbsmie:shibby2511
de1.cactussstp.com:8080:hughmuir2:lisamarie11
yefprelf:dr2gsmab@in1.cactussstp.com:3129
es1.cactussstp.com:8080:yefprelf:dr2gsmab
us-nyc.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
sg-sin.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
"""


def parse_proxies(raw):
    out = []
    seen = set()
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue

        host = port = user = pw = None

        # http://user:pass@host:port
        m = re.match(r"^https?://([^:@]+):([^@]+)@([^:]+):(\d+)$", line)
        if m:
            user, pw, host, port = m.groups()
        else:
            # user:pass@host:port
            m = re.match(r"^([^:@]+):([^@]+)@([^:]+):(\d+)$", line)
            if m:
                user, pw, host, port = m.groups()
            else:
                parts = line.split(":")
                if len(parts) == 4:
                    host, port, user, pw = parts
                elif len(parts) == 2:
                    host, port = parts
                else:
                    continue

        key = f"{host}:{port}:{user}:{pw}"
        if key in seen:
            continue
        seen.add(key)
        out.append({"host": host, "port": port, "user": user, "pw": pw})
    return out


def to_playwright_proxy(p):
    s = f"http://{p['host']}:{p['port']}"
    if p.get("user"):
        s = f"http://{p['user']}:{p['pw']}@{p['host']}:{p['port']}"
    return {"server": f"http://{p['host']}:{p['port']}", "username": p.get("user"), "password": p.get("pw")}


async def test_one(browser, proxy):
    t0 = time.time()
    ctx = None
    try:
        ctx = await browser.new_context(
            proxy=to_playwright_proxy(proxy),
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/139.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 900},
            locale="en-GB",
            timezone_id="Europe/London",
        )
        page = await ctx.new_page()
        resp = await page.goto(TEST_URL, wait_until="domcontentloaded", timeout=TIMEOUT_MS)
        status = resp.status if resp else None
        title = await page.title()
        elapsed = time.time() - t0
        ok = status is not None and status < 400 and "micks" in (title or "").lower()
        return {
            "ok": ok,
            "status": status,
            "title": (title or "")[:80],
            "elapsed": round(elapsed, 2),
            "proxy": f"{proxy['host']}:{proxy['port']}",
            "user": proxy.get("user") or "",
        }
    except Exception as e:
        return {
            "ok": False,
            "error": str(e)[:200],
            "elapsed": round(time.time() - t0, 2),
            "proxy": f"{proxy['host']}:{proxy['port']}",
            "user": proxy.get("user") or "",
        }
    finally:
        if ctx:
            try:
                await ctx.close()
            except Exception:
                pass


async def main():
    proxies = parse_proxies(RAW)
    print(f"[PROXY] parsed {len(proxies)} unique proxies", flush=True)

    results = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox", "--disable-setuid-sandbox",
                "--disable-dev-shm-usage", "--disable-gpu",
                "--disable-blink-features=AutomationControlled",
            ],
        )
        try:
            sem = asyncio.Semaphore(10)

            async def run_one(p, idx):
                async with sem:
                    r = await test_one(browser, p)
                    r["idx"] = idx
                    mark = "✓" if r.get("ok") else "✗"
                    print(
                        f"[{mark}] {idx:02d} {r['proxy']} "
                        f"{r.get('status','')} {r.get('elapsed','')}s "
                        f"{r.get('error','')[:60] if not r.get('ok') else ''}",
                        flush=True,
                    )
                    return r

            tasks = [run_one(p, i + 1) for i, p in enumerate(proxies)]
            results = await asyncio.gather(*tasks)
        finally:
            await browser.close()

    ok = [r for r in results if r.get("ok")]
    ok.sort(key=lambda r: r.get("elapsed", 999))

    print("\n=== WORKING PROXIES (sorted by speed) ===", flush=True)
    for r in ok:
        print(f"✓ {r['proxy']} user={r['user']}  {r['elapsed']}s", flush=True)

    print("\n=== FAILED ===", flush=True)
    for r in results:
        if not r.get("ok"):
            print(f"✗ {r['proxy']} user={r['user']}  {r.get('error','')[:80]}", flush=True)

    with open("proxy_results.json", "w") as f:
        json.dump({"working": ok, "all": results}, f, indent=2)
    print("\n[PROXY] saved proxy_results.json", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
