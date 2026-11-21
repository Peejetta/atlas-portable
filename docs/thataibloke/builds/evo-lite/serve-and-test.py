#!/usr/bin/env python3
"""Local static server with Netlify-style _redirects, plus Playwright checks for EVO Lite."""
from __future__ import annotations

import hashlib
import http.server
import json
import socketserver
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
SHOTS = ROOT / "screenshots"
OUT = ROOT / "test-output"
PORT = 8765


def load_redirects() -> list[tuple[str, str, str]]:
    rules = []
    for line in (SITE / "_redirects").read_text().splitlines():
        parts = line.split()
        if len(parts) >= 3:
            rules.append((parts[0], parts[1], parts[2]))
    return rules


RULES = load_redirects()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def log_message(self, fmt, *args):
        OUT.joinpath("server.log").open("a").write("%s - %s\n" % (self.address_string(), fmt % args))

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        for src, dest, code in RULES:
            if path == src:
                if code == "200":
                    self.path = dest
                    return super().do_GET()
                if code in {"301", "302"}:
                    self.send_response(int(code))
                    self.send_header("Location", dest)
                    self.end_headers()
                    return
        return super().do_GET()


def start_server():
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def launch_browser(p):
    args = [
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--disable-crashpad",
        "--disable-setuid-sandbox",
    ]
    last_err = None
    for kwargs in (
        {"channel": "chrome", "headless": True, "args": args},
        {"executable_path": "/usr/bin/google-chrome", "headless": True, "args": args},
        {"headless": True, "args": args},
    ):
        try:
            return p.chromium.launch(**kwargs)
        except Exception as e:
            last_err = e
    raise RuntimeError(f"Could not launch Chromium/Chrome: {last_err}")



def composite_stages(page, path):
    """Show all 3 stage looks side by side from the live SVG."""
    shots = []
    for n, label in ((0, "Spark"), (3, "Apprentice"), (10, "Local Legend")):
        page.evaluate(
            """(n) => {
                const completed = Array.from({length:n}, (_,i)=>i+1);
                const badges = [];
                if (completed.includes(2)) badges.push('Dinner Planner');
                if (completed.includes(3)) badges.push('Email Sorter');
                if (completed.includes(7)) badges.push('Photo Spotter');
                if (completed.includes(8)) badges.push('Invite Sender');
                if (n===10) badges.push('Starter Pack');
                const state = {version:1,name:'Milo',xp:n*10,completed,skipped:[],badges,notes:{}};
                localStorage.setItem('thataibloke-evo-lite', JSON.stringify(state));
            }""",
            n,
        )
        page.reload(wait_until="domcontentloaded")
        page.wait_for_selector("#app", state="visible")
        page.wait_for_timeout(200)
        look = page.locator("#look")
        shots.append((label, look.screenshot()))
    from PIL import Image, ImageDraw, ImageFont
    import io
    imgs = []
    for label, raw in shots:
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        imgs.append((label, im))
    pad, label_h, gap = 24, 48, 20
    cell_w = max(im.width for _, im in imgs) + pad * 2
    cell_h = max(im.height for _, im in imgs) + pad * 2 + label_h
    canvas = Image.new("RGBA", (cell_w * 3 + gap * 4, cell_h + gap * 2), (251, 250, 247, 255))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except Exception:
        font = ImageFont.load_default()
    for i, (label, im) in enumerate(imgs):
        x = gap + i * (cell_w + gap)
        y = gap
        draw.rounded_rectangle((x, y, x+cell_w, y+cell_h), 18, fill=(255, 245, 235, 255), outline=(231, 228, 221, 255), width=2)
        draw.text((x + cell_w/2, y + 12), label, fill=(13, 13, 20, 255), font=font, anchor="mt")
        ix = x + (cell_w - im.width)//2
        iy = y + label_h + (cell_h - label_h - pad - im.height)//2
        canvas.alpha_composite(im, (ix, iy))
    canvas.convert("RGB").save(path, "PNG")


def ensure_open(page, n):
    page.evaluate("(n) => { const el = document.getElementById('quest-'+n); if (el && !el.open) el.open = true; }", n)
    page.wait_for_selector(f"#actions-{n}", state="visible")

def overflow(page) -> dict:
    return page.evaluate(
        """() => ({
            innerWidth: window.innerWidth,
            scrollWidth: document.documentElement.scrollWidth,
            bodyScroll: document.body.scrollWidth,
            overflow: document.documentElement.scrollWidth > window.innerWidth + 1
        })"""
    )


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    results = {"pass": [], "fail": [], "notes": [], "console": [], "page_errors": []}
    httpd = start_server()
    time.sleep(0.2)
    base = f"http://127.0.0.1:{PORT}"

    def ok(name, detail=""):
        results["pass"].append(name + (f" — {detail}" if detail else ""))
        print("PASS:", name, detail)

    def fail(name, detail=""):
        results["fail"].append(name + (f" — {detail}" if detail else ""))
        print("FAIL:", name, detail)

    with sync_playwright() as p:
        browser = launch_browser(p)
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            accept_downloads=True,
        )
        page = context.new_page()
        console_msgs = []

        def on_console(msg):
            entry = {"type": msg.type, "text": msg.text}
            console_msgs.append(entry)
            results["console"].append(f"{msg.type}: {msg.text}")

        def on_page_error(err):
            results["page_errors"].append(str(err))

        page.on("console", on_console)
        page.on("pageerror", on_page_error)
        page.on("dialog", lambda dialog: dialog.accept())

        # --- Load /evo via rewrite ---
        resp = page.goto(f"{base}/evo", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector("#app", state="visible", timeout=10000)
        title = page.title()
        if resp and resp.status == 200 and "EVO Lite" in title:
            ok("Load /evo rewrite", f"status {resp.status}, title {title}")
        else:
            fail("Load /evo rewrite", f"status {getattr(resp,'status',None)}, title {title}")

        if page.locator("svg#sidekick").count() == 1 and page.locator("canvas#look").count() == 0:
            ok("Inline SVG sidekick present (no #look canvas)")
        else:
            fail("Inline SVG sidekick", f"svg={page.locator('svg#sidekick').count()} canvas={page.locator('canvas#look').count()}")
        stage_class = page.locator("#look").get_attribute("class") or ""
        if "stage-0" in stage_class:
            ok("Initial stage class is Spark (stage-0)", stage_class)
        else:
            fail("Initial stage class", stage_class)

        page.screenshot(path=str(SHOTS / "desktop-initial.png"), full_page=True)

        # also confirm evo.html
        r2 = page.request.get(f"{base}/evo.html")
        if r2.status == 200:
            ok("Load /evo.html", f"status {r2.status}")
        else:
            fail("Load /evo.html", f"status {r2.status}")

        # Quest destination pages
        hrefs = page.eval_on_selector_all("#quests a.btn", "els => els.map(e => e.getAttribute('href'))")
        expected = [
            "/start-here",
            "/blog/chatgpt-for-beginners-five-everyday-jobs",
            "/blog/chatgpt-for-beginners-five-everyday-jobs",
            "/blog/chatgpt-for-beginners-five-everyday-jobs",
            "/blog/one-line-better-ai-answers",
            "/blog/prompt-that-doesnt-need-rewrites",
            "/blog/is-this-photo-real",
            "/invite-card",
            "/start-here",
            "/start-here",
        ]
        if hrefs == expected:
            ok("Quest hrefs match existing site paths", str(hrefs))
        else:
            fail("Quest hrefs", f"got {hrefs}")
        for href in sorted(set(hrefs)):
            r = page.request.get(f"{base}{href}")
            if r.status == 200 and len(r.body()) > 100:
                ok(f"Quest link resolves {href}", f"status {r.status}")
            else:
                fail(f"Quest link resolves {href}", f"status {r.status}")

        # Naming + core loop
        page.fill("#name", "Milo")
        page.click("#name-button")
        page.wait_for_timeout(200)
        stats = page.locator("#stats").inner_text()
        if "Spark" in stats and "Level 1" in stats and "0 XP" in stats:
            ok("Named sidekick starts at Spark L1 0 XP", stats)
        else:
            fail("Named sidekick start state", stats)
        open_ids = page.evaluate("() => [...document.querySelectorAll('#quests > details')].map((d,i)=>d.open?i+1:null).filter(Boolean)")
        if open_ids == [1]:
            ok("Only the next quest is expanded after naming", str(open_ids))
        else:
            fail("Default expanded quest after naming", str(open_ids))

        # Skip / not yet should not award XP
        ensure_open(page, 1)
        page.click("#skip-1")
        page.wait_for_timeout(150)
        stats = page.locator("#stats").inner_text()
        if "0 XP" in stats:
            ok("Skip awards no XP", stats)
        else:
            fail("Skip awards no XP", stats)
        page.click("#wait-1")
        page.wait_for_timeout(150)
        if "0 XP" in page.locator("#stats").inner_text():
            ok("Not yet awards no XP")
        else:
            fail("Not yet awards no XP", page.locator("#stats").inner_text())

        # Complete first two: level up to 2 at 20 XP; dinner badge on #2
        page.click("#done-1")
        page.wait_for_timeout(150)
        stats = page.locator("#stats").inner_text()
        if "10 XP" in stats and "Level 1" in stats:
            ok("First quest: 10 XP Level 1", stats)
        else:
            fail("First quest XP/level", stats)
        open_ids = page.evaluate("() => [...document.querySelectorAll('#quests > details')].map((d,i)=>d.open?i+1:null).filter(Boolean)")
        if open_ids == [2]:
            ok("Completing a quest auto-opens the next one", str(open_ids))
        else:
            fail("Auto-open next quest", str(open_ids))

        ensure_open(page, 2)
        page.click("#done-2")
        page.wait_for_timeout(200)
        stats = page.locator("#stats").inner_text()
        badges = page.locator("#badges").inner_text()
        badges_l = badges.lower()
        if "20 XP" in stats and "Level 2" in stats and "dinner planner" in badges_l:
            ok("Level up to 2 and Dinner Planner badge", f"{stats} | {badges}")
        else:
            fail("Level up / Dinner Planner", f"{stats} | {badges}")

        # Third quest: Apprentice
        ensure_open(page, 3)
        page.click("#done-3")
        page.wait_for_timeout(200)
        stats = page.locator("#stats").inner_text()
        badges = page.locator("#badges").inner_text()
        stage_note = page.locator("#stage-note").inner_text()
        badges_l = badges.lower()
        if "Apprentice" in stats and "30 XP" in stats and "email sorter" in badges_l:
            ok("Evolution to Apprentice at 3 quests", f"{stats} | {badges} | {stage_note}")
        else:
            fail("Apprentice evolution", f"{stats} | {badges} | {stage_note}")
        page.screenshot(path=str(SHOTS / "desktop-apprentice.png"), full_page=True)

        # Remaining quests 4-10
        for n in range(4, 11):
            ensure_open(page, n)
            page.click(f"#done-{n}")
            page.wait_for_timeout(120)

        stats = page.locator("#stats").inner_text()
        badges = page.locator("#badges").inner_text()
        count = page.locator("#count").inner_text()
        needed = ["Local Legend", "Level 6", "100 XP"]
        badge_needed = ["Dinner Planner", "Email Sorter", "Photo Spotter", "Invite Sender", "Starter Pack"]
        badges_l = badges.lower()
        if all(s in stats for s in needed) and all(b.lower() in badges_l for b in badge_needed) and "10 of 10" in count:
            ok("All 10 complete: Local Legend L6 100 XP and all badges", f"{stats} | {badges} | {count}")
        else:
            fail("Full completion state", f"{stats} | {badges} | {count}")
        page.screenshot(path=str(SHOTS / "desktop-local-legend.png"), full_page=True)

        # Repeat completion should stay 100 XP
        # buttons should be disabled
        disabled = page.locator("#done-1").is_disabled()
        if disabled:
            ok("Completed quests cannot be ticked again")
        else:
            fail("Repeat completion not disabled")

        # PNG download
        with page.expect_download() as dlinfo:
            page.click("#png")
        download = dlinfo.value
        png_path = OUT / "evo-lite-card.png"
        download.save_as(str(png_path))
        if png_path.exists() and png_path.stat().st_size > 1000 and png_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n":
            ok("PNG share card downloads", f"{png_path.stat().st_size} bytes")
        else:
            fail("PNG share card download", f"exists={png_path.exists()} size={png_path.stat().st_size if png_path.exists() else 0}")

        # Export backup (controls live in a collapsed details panel)
        page.locator("details").filter(has=page.locator("#export")).locator(":scope > summary").click()
        page.wait_for_selector("#export", state="visible")
        with page.expect_download() as dlinfo:
            page.click("#export")
        backup = dlinfo.value
        backup_path = OUT / "evo-lite-backup.json"
        backup.save_as(str(backup_path))
        try:
            data = json.loads(backup_path.read_text())
            if data.get("name") == "Milo" and data.get("xp") == 100 and len(data.get("completed", [])) == 10:
                ok("JSON export has full progress", f"keys={list(data)}")
            else:
                fail("JSON export contents", json.dumps(data)[:400])
        except Exception as e:
            fail("JSON export parse", str(e))
            data = None

        # Reset
        page.click("#reset")
        page.wait_for_timeout(200)
        stats = page.locator("#stats").inner_text()
        name = page.locator("#display-name").inner_text()
        stored = page.evaluate("() => localStorage.getItem('thataibloke-evo-lite')")
        if "Spark" in stats and "0 XP" in stats and name == "Name your sidekick" and not stored:
            ok("Reset clears progress and storage", stats)
        else:
            fail("Reset", f"{stats} | {name} | storage={stored}")
        page.screenshot(path=str(SHOTS / "desktop-reset.png"), full_page=True)

        # Import backup
        if backup_path.exists():
            page.set_input_files("#import", str(backup_path))
            page.wait_for_timeout(300)
            stats = page.locator("#stats").inner_text()
            badges = page.locator("#badges").inner_text()
            if "Local Legend" in stats and "100 XP" in stats and "starter pack" in badges.lower():
                ok("Import restores full progress", stats)
            else:
                fail("Import restore", f"{stats} | {badges}")

        # Three stage looks side by side
        try:
            composite_path = SHOTS / "evo-lite-stages.png"
            composite_stages(page, composite_path)
            if composite_path.exists() and composite_path.stat().st_size > 1000:
                ok("Stage composite written", f"{composite_path.stat().st_size} bytes")
            else:
                fail("Stage composite missing")
            # restore completed state for any later desktop checks (reload already happened)
            page.evaluate("""() => {
                const completed = [1,2,3,4,5,6,7,8,9,10];
                const state = {version:1,name:'Milo',xp:100,completed,skipped:[],badges:['Dinner Planner','Email Sorter','Photo Spotter','Invite Sender','Starter Pack'],notes:{}};
                localStorage.setItem('thataibloke-evo-lite', JSON.stringify(state));
            }""")
            page.reload(wait_until="domcontentloaded")
            page.wait_for_selector("#app", state="visible")
        except Exception as e:
            fail("Stage composite", str(e))

        # Shed listing
        shed = page.goto(f"{base}/shed", wait_until="domcontentloaded")
        shed_ok = page.locator('a[href="/evo"]').count() > 0 and "prototype" in page.locator("a[href='/evo']").locator("xpath=..").inner_text().lower()
        if shed and shed.status == 200 and shed_ok:
            ok("Shed lists EVO Lite as prototype")
        else:
            fail("Shed listing", f"status={getattr(shed,'status',None)}")
        page.screenshot(path=str(SHOTS / "desktop-shed.png"), full_page=True)

        # Mobile 390px
        mobile = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
            accept_downloads=True,
        )
        mpage = mobile.new_page()
        m_console = []
        mpage.on("console", lambda msg: m_console.append(f"{msg.type}: {msg.text}"))
        mpage.on("pageerror", lambda err: results["page_errors"].append("mobile: " + str(err)))
        mpage.on("dialog", lambda dialog: dialog.accept())
        mpage.goto(f"{base}/evo", wait_until="domcontentloaded")
        mpage.wait_for_selector("#app", state="visible")
        # After import in the other context, this is a fresh browser context so empty
        ov = overflow(mpage)
        mpage.screenshot(path=str(SHOTS / "mobile-initial-390.png"), full_page=True)
        if not ov["overflow"]:
            ok("Mobile 390px initial: no horizontal overflow", str(ov))
        else:
            fail("Mobile 390px initial overflow", str(ov))

        mpage.fill("#name", "Milo")
        mpage.click("#name-button")
        # complete 3 for apprentice layout, then all 10
        for n in range(1, 11):
            ensure_open(mpage, n)
            mpage.click(f"#done-{n}")
            if n == 3:
                mpage.screenshot(path=str(SHOTS / "mobile-apprentice-390.png"), full_page=True)
                ov3 = overflow(mpage)
                if not ov3["overflow"]:
                    ok("Mobile 390px apprentice: no overflow", str(ov3))
                else:
                    fail("Mobile 390px apprentice overflow", str(ov3))
        mpage.screenshot(path=str(SHOTS / "mobile-local-legend-390.png"), full_page=True)
        ov10 = overflow(mpage)
        stats = mpage.locator("#stats").inner_text()
        if "Local Legend" in stats and not ov10["overflow"]:
            ok("Mobile 390px completed: Local Legend, no overflow", f"{stats} | {ov10}")
        elif "Local Legend" not in stats:
            fail("Mobile completion", stats)
        else:
            fail("Mobile 390px completed overflow", str(ov10))

        # Console errors on first page, ignoring likely third-party analytics
        def is_our_error(text: str) -> bool:
            t = text.lower()
            ignore = ["googletagmanager", "google-analytics", "gtag", "favicon.ico", "failed to load resource: net::err_blocked", "net::err_connection", "status of 404 (file not found)"]
            if any(x in t for x in ignore):
                return False
            return True

        our_errors = [m for m in console_msgs if m["type"] in {"error"} and is_our_error(m["text"])]
        our_mobile_errors = [m for m in m_console if m.lower().startswith("error:") and is_our_error(m)]
        page_errs = [e for e in results["page_errors"] if is_our_error(e)]
        if not our_errors and not our_mobile_errors and not page_errs:
            ok("No app console/page errors on load or during loop")
        else:
            fail("Console/page errors", json.dumps({"desktop": our_errors, "mobile": our_mobile_errors, "page": page_errs}))
        results["notes"].append("All console messages: " + json.dumps(results["console"] + m_console)[:4000])

        mobile.close()
        context.close()
        browser.close()

    httpd.shutdown()
    (OUT / "results.json").write_text(json.dumps(results, indent=2))
    print("\n==== SUMMARY ====")
    print("PASS", len(results["pass"]))
    print("FAIL", len(results["fail"]))
    for f in results["fail"]:
        print(" -", f)
    return 0 if not results["fail"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
