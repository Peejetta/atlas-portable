#!/usr/bin/env python3
"""Browser and installability checks for the private ADHD Tax Tracker PWA."""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
RESULTS = ROOT / "tests" / "results.json"


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_http(url: str, timeout: float = 8.0) -> None:
    end = time.time() + timeout
    last = None
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    return
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(0.1)
    raise SystemExit(f"Server did not start: {last}")


def start_server(port: int) -> subprocess.Popen:
    return subprocess.Popen(
        [sys.executable, str(ROOT / "serve.py"), str(port)],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def run() -> int:
    from playwright.sync_api import sync_playwright

    port = free_port()
    base = f"http://127.0.0.1:{port}"
    proc = start_server(port)
    failures = []
    notes = {}
    try:
        wait_http(base + "/")
        SHOTS.mkdir(exist_ok=True)

        # Manifest and icon checks over HTTP
        with urllib.request.urlopen(base + "/manifest.webmanifest") as r:
            ctype = r.headers.get("Content-Type", "")
            manifest = json.loads(r.read().decode("utf-8"))
            notes["manifest_content_type"] = ctype
            if "application/manifest+json" not in ctype and "application/json" not in ctype:
                failures.append(f"manifest Content-Type was {ctype}")
        for key in ("name", "short_name", "start_url", "display", "icons", "theme_color", "background_color"):
            if key not in manifest:
                failures.append(f"manifest missing {key}")
        if manifest.get("display") not in ("standalone", "fullscreen", "minimal-ui"):
            failures.append(f"display is {manifest.get('display')}")
        sizes = {icon.get("sizes"): icon for icon in manifest.get("icons", [])}
        if "192x192" not in sizes or "512x512" not in sizes:
            failures.append("manifest is missing 192 or 512 icons")
        for icon in manifest.get("icons", []):
            src = icon["src"]
            url = base + "/" + src.lstrip("./")
            try:
                with urllib.request.urlopen(url) as r:
                    if r.status != 200:
                        failures.append(f"icon {src} status {r.status}")
                    data = r.read()
                    if not data.startswith(b"\x89PNG"):
                        failures.append(f"icon {src} is not a PNG")
            except Exception as exc:  # noqa: BLE001
                failures.append(f"icon {src} failed: {exc}")

        with urllib.request.urlopen(base + "/sw.js") as r:
            sw = r.read().decode("utf-8")
            if "addEventListener(\"fetch\"" not in sw and "addEventListener('fetch'" not in sw:
                failures.append("service worker has no fetch handler")

        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(
                viewport={"width": 390, "height": 844},
                device_scale_factor=2,
                is_mobile=True,
                has_touch=True,
                locale="en-AU",
                timezone_id="Australia/Brisbane",
                reduced_motion="reduce",
                user_agent=(
                    "Mozilla/5.0 (Linux; Android 14; Pixel 7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Mobile Safari/537.36"
                ),
            )
            context.grant_permissions(["notifications"])
            page = context.new_page()
            page.goto(base + "/", wait_until="networkidle")

            title = page.title()
            if "ADHD Tax Tracker" not in title:
                failures.append(f"unexpected title: {title}")
            robots = page.locator('meta[name="robots"]').get_attribute("content") or ""
            if "noindex" not in robots:
                failures.append("missing noindex")

            # Service worker
            sw_ok = page.evaluate(
                """async () => {
                  if (!('serviceWorker' in navigator)) return {ok:false, reason:'no API'};
                  const ready = await navigator.serviceWorker.ready;
                  return {ok: !!ready, scope: ready.scope, active: !!(ready.active)};
                }"""
            )
            notes["service_worker"] = sw_ok
            if not sw_ok.get("ok"):
                failures.append(f"service worker did not become ready: {sw_ok}")

            # Offline reload after SW is ready
            page.evaluate("() => navigator.serviceWorker.ready")
            # Give precache a moment if needed
            page.wait_for_timeout(500)
            context.set_offline(True)
            page.reload(wait_until="domcontentloaded")
            offline_h1 = page.locator("h1").inner_text()
            if "ADHD Tax Tracker" not in offline_h1:
                failures.append(f"offline reload failed, h1={offline_h1!r}")
            else:
                notes["offline_reload"] = "ok"
            context.set_offline(False)

            # Chrome's own installability errors (Lighthouse 12 dropped the PWA category)
            try:
                cdp = context.new_cdp_session(page)
                inst = cdp.send("Page.getInstallabilityErrors")
                notes["chrome_installability_errors"] = inst
                errors = inst.get("installabilityErrors") or inst.get("errors") or inst
                # An empty list means Chrome did not report a blocker.
                if isinstance(errors, list) and errors:
                    # localhost http is allowed; ignore only if truly blocking
                    names = []
                    for err in errors:
                        if isinstance(err, dict):
                            names.append(err.get("errorId") or err.get("errorId") or str(err))
                        else:
                            names.append(str(err))
                    notes["chrome_installability_error_ids"] = names
                    blocking = [n for n in names if n not in ("in-incognito",)]
                    if blocking:
                        failures.append("Chrome installability errors: " + ", ".join(blocking))
            except Exception as exc:  # noqa: BLE001
                notes["chrome_installability_errors"] = f"unavailable: {exc}"

            # Sample list and totals
            page.locator("#btn-sample").click()
            page.wait_for_timeout(200)
            totals = page.locator(".total .num").all_inner_texts()
            notes["sample_totals"] = totals
            if len(totals) != 3:
                failures.append(f"expected 3 totals, got {totals}")
            # monthly: 17.99 + 29.99 + 12.99 + 10 + 59 = 129.97
            if totals and totals[0] != "A$129.97":
                failures.append(f"sample monthly total was {totals[0]}")
            items = page.locator("#list .item")
            if items.count() != 5:
                failures.append(f"sample list had {items.count()} items")

            # Wait for the toast to clear so it does not sit on the stills
            page.wait_for_function(
                "() => document.getElementById('toast') && document.getElementById('toast').style.display === 'none'",
                timeout=5000,
            )

            def scroll_under_header(selector):
                page.evaluate(
                    """(selector) => {
                      const header = document.querySelector('header.top');
                      const el = document.querySelector(selector);
                      let y = 0;
                      for (let n = el; n; n = n.offsetParent) y += n.offsetTop;
                      const top = y - (header ? header.offsetHeight + 10 : 10);
                      window.scrollTo({top: Math.max(0, top), behavior: "instant"});
                    }""",
                    selector,
                )
                page.wait_for_timeout(300)

            # Main viewport screenshot (not full page): totals under the sticky header
            scroll_under_header("#totals")
            main_path = SHOTS / "main-390x844.png"
            page.screenshot(path=str(main_path), full_page=False)
            notes["screenshot_main"] = str(main_path)

            # Add-subscription flow: open the custom form and frame the form, not just the chips
            page.locator("#btn-custom").click()
            page.wait_for_selector("#custom:not(.hidden)")
            page.locator("#c-name").fill("Test Club")
            page.locator("#c-price").fill("15")
            scroll_under_header("#custom")
            add_path = SHOTS / "add-subscription-390x844.png"
            page.screenshot(path=str(add_path), full_page=False)
            notes["screenshot_add"] = str(add_path)

            page.locator("#custom button[type='submit']").click()
            page.wait_for_timeout(200)
            names = page.locator("#list .item h3").all_inner_texts()
            if "Test Club" not in names:
                failures.append(f"custom add failed, names={names}")

            # ICS download
            with page.expect_download() as dl_info:
                page.locator("#btn-ics").click()
            download = dl_info.value
            ics_path = SHOTS / "sample.ics"
            download.save_as(str(ics_path))
            ics_body = ics_path.read_text(encoding="utf-8", errors="replace")
            if "BEGIN:VCALENDAR" not in ics_body or "BEGIN:VEVENT" not in ics_body:
                failures.append("ics download was not a calendar file")
            notes["ics_download"] = "ok"
            ics_path.unlink(missing_ok=True)

            # Reminder button is present and notification API is visible
            remind = page.locator("#btn-remind").inner_text()
            notes["remind_button"] = remind

            # Manifest is linked
            href = page.locator('link[rel="manifest"]').get_attribute("href")
            if not href:
                failures.append("no manifest link")

            browser.close()

        # Lighthouse, if the CLI is available or can be installed quickly
        lighthouse = run_lighthouse(base)
        notes["lighthouse"] = lighthouse
        lighthouse_pwa = run_lighthouse_pwa_v11(base)
        notes["lighthouse_pwa_v11"] = lighthouse_pwa
        if lighthouse_pwa.get("ran"):
            pwa_score = ((lighthouse_pwa.get("categories") or {}).get("pwa") or {}).get("score")
            notes["lighthouse_pwa_v11_score"] = pwa_score
            failed_install = []
            for key, audit in (lighthouse_pwa.get("audits") or {}).items():
                if key in ("installable-manifest", "service-worker") and audit.get("score") == 0:
                    failed_install.append(key)
            if failed_install:
                failures.append("lighthouse 11 PWA failed: " + ", ".join(failed_install))
        if lighthouse.get("ran"):
            cats = lighthouse.get("categories") or {}
            pwa = cats.get("pwa")
            # Newer Lighthouse may use installable audits rather than a PWA category score.
            audits = lighthouse.get("audits") or {}
            notes["lighthouse_pwa_category"] = pwa
            installable = audits.get("installable-manifest") or audits.get("webapp-install-banner")
            notes["lighthouse_installable"] = installable
            failed_install = []
            for key in (
                "installable-manifest",
                "service-worker",
                "splash-screen",
                "themed-omnibox",
                "maskable-icon",
                "viewport",
                "apple-touch-icon",
            ):
                audit = audits.get(key)
                if not audit:
                    continue
                score = audit.get("score")
                notes.setdefault("lighthouse_audits", {})[key] = {
                    "score": score,
                    "title": audit.get("title"),
                }
                # 1 is pass, 0 is fail. null is not applicable.
                if score == 0 and key in ("installable-manifest", "service-worker", "viewport"):
                    failed_install.append(key)
            if failed_install:
                failures.append("lighthouse failed: " + ", ".join(failed_install))
        else:
            notes["lighthouse_skip"] = lighthouse.get("reason", "not run")

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

    RESULTS.write_text(json.dumps({"failures": failures, "notes": notes}, indent=2), encoding="utf-8")
    if failures:
        print("E2E FAILURES:")
        for f in failures:
            print(" -", f)
        print(json.dumps(notes, indent=2))
        return 1
    print("E2E passed")
    print(json.dumps(notes, indent=2))
    return 0


def run_lighthouse(base: str) -> dict:
    out = ROOT / "tests" / "lighthouse.json"
    # Prefer a local or PATH binary. Do not fail the suite if install is unavailable.
    cmd = None
    which = shutil_which("lighthouse")
    if which:
        cmd = [which]
    else:
        # Try npx with a short cache, no upgrade surprises
        cmd = ["npx", "--yes", "--package=lighthouse@12", "lighthouse"]
    args = cmd + [
        base + "/",
        "--only-categories=pwa,accessibility",
        "--chrome-flags=--headless=new --no-sandbox --disable-gpu",
        "--output=json",
        f"--output-path={out}",
        "--quiet",
        "--disable-storage-reset",
    ]
    try:
        proc = subprocess.run(
            args,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
        return {"ran": False, "reason": str(exc)}
    if proc.returncode != 0 or not out.exists():
        return {
            "ran": False,
            "reason": f"exit {proc.returncode}",
            "stderr": (proc.stderr or "")[-2000:],
            "stdout": (proc.stdout or "")[-1000:],
        }
    data = json.loads(out.read_text(encoding="utf-8"))
    cats = {
        k: {"score": v.get("score"), "title": v.get("title")}
        for k, v in (data.get("categories") or {}).items()
    }
    audits = {}
    for key, audit in (data.get("audits") or {}).items():
        if key.startswith("pwa") or key in (
            "installable-manifest",
            "service-worker",
            "splash-screen",
            "themed-omnibox",
            "maskable-icon",
            "viewport",
            "apple-touch-icon",
            "is-on-https",
        ) or "install" in key or "offline" in key or "manifest" in key:
            audits[key] = {
                "score": audit.get("score"),
                "title": audit.get("title"),
                "explanation": (audit.get("explanation") or audit.get("displayValue") or "")[:300],
            }
    return {"ran": True, "categories": cats, "audits": audits}


def run_lighthouse_pwa_v11(base: str) -> dict:
    """Lighthouse 12 removed the PWA category. Use 11.7.1 for installability audits."""
    out = ROOT / "tests" / "lighthouse-pwa-v11.json"
    args = [
        "npx",
        "--yes",
        "--package=lighthouse@11.7.1",
        "lighthouse",
        base + "/",
        "--only-categories=pwa",
        "--chrome-flags=--headless=new --no-sandbox --disable-gpu",
        "--output=json",
        f"--output-path={out}",
        "--quiet",
        "--disable-storage-reset",
    ]
    try:
        proc = subprocess.run(
            args,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
        return {"ran": False, "reason": str(exc)}
    if proc.returncode != 0 or not out.exists():
        return {
            "ran": False,
            "reason": f"exit {proc.returncode}",
            "stderr": (proc.stderr or "")[-2000:],
            "stdout": (proc.stdout or "")[-1000:],
        }
    data = json.loads(out.read_text(encoding="utf-8"))
    cats = {
        k: {"score": v.get("score"), "title": v.get("title")}
        for k, v in (data.get("categories") or {}).items()
    }
    want = (
        "installable-manifest",
        "service-worker",
        "splash-screen",
        "themed-omnibox",
        "maskable-icon",
        "viewport",
        "apple-touch-icon",
        "is-on-https",
        "works-offline",
        "offline-start-url",
    )
    audits = {}
    for key, audit in (data.get("audits") or {}).items():
        if key in want or "install" in key or "manifest" in key or "offline" in key or "pwa" in key:
            audits[key] = {
                "score": audit.get("score"),
                "title": audit.get("title"),
                "explanation": (audit.get("explanation") or audit.get("displayValue") or "")[:400],
            }
            details = audit.get("details") or {}
            if details.get("items") or details.get("errors") or details.get("type"):
                audits[key]["details_type"] = details.get("type")
                if details.get("items"):
                    audits[key]["items"] = details.get("items")[:8]
    return {"ran": True, "lighthouseVersion": data.get("lighthouseVersion"), "categories": cats, "audits": audits}


def shutil_which(name: str):
    import shutil

    return shutil.which(name)


if __name__ == "__main__":
    raise SystemExit(run())
