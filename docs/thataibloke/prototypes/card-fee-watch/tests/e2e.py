#!/usr/bin/env python3
"""Browser checks for the private Card Fee Watch prototype. Local only."""
from __future__ import annotations
import json, socket, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
RESULTS = ROOT / "tests" / "results.json"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_http(url: str) -> None:
    end = time.time() + 8
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.1)
    raise SystemExit("server did not start")


def main() -> int:
    from playwright.sync_api import sync_playwright
    port = free_port()
    base = f"http://127.0.0.1:{port}/"
    proc = subprocess.Popen([sys.executable, str(ROOT / "serve.py"), str(port)], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    checks: list[tuple[str, bool, str]] = []
    console_errors: list[str] = []
    external_requests: list[str] = []
    visit_posts: list[str] = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), str(detail)))
        print(("ok   - " if ok else "FAIL - ") + name + (f"  [{detail}]" if detail and not ok else ""))

    try:
        wait_http(base)
        SHOTS.mkdir(exist_ok=True)
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            for label, vp, mobile in [("desktop-1280", {"width": 1280, "height": 900}, False),
                                      ("mobile-390x844", {"width": 390, "height": 844}, True)]:
                ctx = browser.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile,
                                          device_scale_factor=2 if mobile else 1, accept_downloads=True)
                page = ctx.new_page()
                def on_request(r, _label=label):
                    url = r.url
                    if (not url.startswith(base) and not url.startswith("blob:") and not url.startswith("data:")):
                        external_requests.append(url)
                    path = url.split("?", 1)[0]
                    if path.rstrip("/").endswith("/api/visit") and r.method == "POST":
                        visit_posts.append(r.post_data or "")
                page.on("console", lambda m: m.type == "error" and console_errors.append(f"{label}: {m.text}"))
                page.on("pageerror", lambda e: console_errors.append(f"{label}: pageerror {e}"))
                page.on("request", on_request)
                page.goto(base, wait_until="load")
                page.wait_for_function("document.readyState === 'complete'")
                # Visit ping can finish in JS without Playwright marking it network-idle,
                # so wait briefly for the same-origin POST instead of networkidle.
                deadline = time.time() + 3
                while time.time() < deadline and not visit_posts:
                    page.wait_for_timeout(50)
                page.wait_for_timeout(200)

                if label.startswith("desktop"):
                    robots = page.locator('meta[name="robots"]').get_attribute("content")
                    check("robots meta is noindex,nofollow", robots == "noindex,nofollow", robots)
                    check("Private prototype badge visible", page.locator(".priv").inner_text().strip() == "Private prototype")
                    check("no em dashes in page text", "\u2014" not in page.content())
                    check("visit ping fired on load", len(visit_posts) >= 1, visit_posts)
                    joined = " ".join(visit_posts).lower()
                    check("visit ping body has no typed numbers",
                          all(x not in joined for x in ("20000", "20,000", "sales", "fees", "300")), joined)
                    cookies = ctx.cookies()
                    check("no cookies set", len(cookies) == 0, cookies)
                    with urllib.request.urlopen(base + "api/visit", timeout=2) as resp:
                        count = json.loads(resp.read().decode())
                    check("visit counter incremented", (count.get("visits") or 0) >= 1, count)
                    footer = page.locator("footer").inner_text()
                    check("footer says numbers stay put and only page opens are counted",
                          "Your numbers never leave this page" in footer and "We only count that the page was opened" in footer, footer)
                    page.screenshot(path=str(SHOTS / f"{label}-start.png"), full_page=False)

                    # validation
                    page.click("#go")
                    check("empty form shows errors", page.locator("#errors").is_visible())
                    check("results hidden on error", not page.locator("#results").is_visible())

                # quick flow, timed
                t0 = time.time()
                page.fill("#sales", "20,000")
                page.fill("#fees", "300")
                page.locator('#prov input[value="Square"]').check(force=True)
                page.click("#go")
                page.wait_for_selector("#results:not(.hidden)")
                elapsed = time.time() - t0
                check(f"{label}: effective rate 1.50%", page.locator("#eff").inner_text() == "1.50%", page.locator("#eff").inner_text())
                check(f"{label}: annual fees A$3,600", page.locator("#annual").inner_text() == "A$3,600", page.locator("#annual").inner_text())
                check(f"{label}: flow under 60s (automated)", elapsed < 60, f"{elapsed:.2f}s")

                if label.startswith("desktop"):
                    rows = page.locator("#tbody tr")
                    check("table has 10 rows (all verified, including two Tyro plans)", rows.count() == 10, rows.count())
                    sq = page.locator('#tbody tr[data-id="square"]')
                    check("Square row flagged as current", "You use this" in sq.inner_text())
                    check("Square est yearly A$3,840", sq.locator("td.est").inner_text() == "A$3,840", sq.locator("td.est").inner_text())
                    check("Square diff A$240 more", sq.locator("td.diff").inner_text() == "Est. A$240 more a year")
                    wp = page.locator('#tbody tr[data-id="westpac"]')
                    check("Westpac est yearly A$2,193", wp.locator("td.est").inner_text() == "A$2,193", wp.locator("td.est").inner_text())
                    ty = page.locator('#tbody tr[data-id="tyro-lite"]')
                    check("Tyro Pro Lite shows 1.30% and $19 monthly", "1.30%" in ty.inner_text() and "$19" in ty.inner_text(), ty.inner_text())
                    check("Tyro Lite est yearly A$3,348", ty.locator("td.est").inner_text() == "A$3,348", ty.locator("td.est").inner_text())
                    typ = page.locator('#tbody tr[data-id="tyro-pro"]')
                    check("Tyro Pro est yearly A$3,468", typ.locator("td.est").inner_text() == "A$3,468", typ.locator("td.est").inner_text())
                    check("every verified row links an official page dated 20 Nov 2026",
                          page.locator("#tbody tr >> text=checked 20 Nov 2026").count() == 10)
                    check("factual disclaimer present", "not financial advice" in page.locator(".factual").inner_text())
                    check("no 'best' or 'recommend' wording in results",
                          all(w not in page.locator("#results").inner_text().lower() for w in ["best for you", "we recommend", "you should switch"]))
                    page.select_option("#sort", "cost")
                    first = page.locator("#tbody tr").first.get_attribute("data-id")
                    last = page.locator("#tbody tr").last.get_attribute("data-id")
                    check("sort by cost puts Westpac first, Stripe last", first == "westpac" and last == "stripe", f"{first}..{last}")
                    page.select_option("#sort", "az")
                    page.screenshot(path=str(SHOTS / f"{label}-results.png"), full_page=True)

                    # breakdown mode
                    page.click("#mode-breakdown")
                    page.fill("#inPerson", "15000"); page.fill("#online", "5000")
                    page.fill("#txFees", "280"); page.fill("#rental", "25"); page.fill("#avgSale", "100")
                    page.click("#go")
                    check("breakdown effective rate 1.53%", page.locator("#eff").inner_text() == "1.53%", page.locator("#eff").inner_text())
                    nab = page.locator('#tbody tr[data-id="nab"] td.est').inner_text()
                    check("NAB shows 'check quote' for online sales", "Check quote" in nab, nab)
                    tyl = page.locator('#tbody tr[data-id="tyro-lite"] td.est').inner_text()
                    check("Tyro Lite shows 'check quote' for online sales", "Check quote" in tyl, tyl)

                    # ics download
                    page.select_option("#day", "5")
                    with page.expect_download() as dl:
                        page.click("#ics")
                    d = dl.value
                    path = SHOTS.parent / "tests" / "downloaded.ics"
                    d.save_as(str(path))
                    raw = path.read_bytes()
                    txt = raw.decode("utf-8")
                    check(".ics filename", d.suggested_filename == "card-fee-check-monthly.ics", d.suggested_filename)
                    check(".ics uses CRLF and wraps VCALENDAR", txt.startswith("BEGIN:VCALENDAR\r\n") and txt.endswith("END:VCALENDAR\r\n"))
                    check(".ics has monthly RRULE on day 5", "RRULE:FREQ=MONTHLY;BYMONTHDAY=5" in txt)
                    check(".ics has April 2027 statement reminder", "DTSTART;VALUE=DATE:20270501" in txt)
                    check(".ics carries this check's rate", "1.53%" in txt.replace("\r\n ", ""))
                    check(".ics lines <= 75 octets", all(len(l.encode()) <= 75 for l in txt.split("\r\n")))
                else:
                    check("mobile: card list shown, table hidden",
                          page.locator("#cards").is_visible() and not page.locator(".tbl-wrap").is_visible())
                    sw = page.evaluate("document.documentElement.scrollWidth")
                    check("mobile: no horizontal scroll", sw <= 390, sw)
                    page.evaluate("window.scrollTo(0,0)")
                    page.screenshot(path=str(SHOTS / f"{label}-results.png"), full_page=True)
                    page.locator("#results").scroll_into_view_if_needed()
                    page.evaluate("document.getElementById('results').scrollIntoView({block:'start'})")
                    page.wait_for_timeout(400)
                    page.screenshot(path=str(SHOTS / f"{label}-results-viewport.png"))
                ctx.close()
            # mobile start screenshot in a fresh context
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
            page = ctx.new_page()
            page.on("console", lambda m: m.type == "error" and console_errors.append(f"mobile-start: {m.text}"))
            page.goto(base, wait_until="load"); page.wait_for_timeout(300)
            page.screenshot(path=str(SHOTS / "mobile-390x844-start.png"))
            ctx.close()
            browser.close()
        check("zero console errors", not console_errors, console_errors)
        check("no external network requests (browser-only)", not external_requests, external_requests)
    finally:
        proc.terminate()
    failed = [c for c in checks if not c[1]]
    RESULTS.write_text(json.dumps({"run": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "passed": len(checks) - len(failed),
                                   "failed": len(failed), "checks": [{"name": n, "ok": o, "detail": d} for n, o, d in checks]}, indent=2))
    print(f"\n{len(checks) - len(failed)} passed, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
