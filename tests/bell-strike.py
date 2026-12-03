"""Browser-to-independent-process regression for the experimental clock/strike API."""
from pathlib import Path
from statistics import median
import argparse
import re
import json
import subprocess
import sys
import tempfile
import platform
from datetime import datetime, timezone
from importlib.metadata import version
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
experiment = root / "experiments/bell-strike"
arg = argparse.ArgumentParser(description=__doc__)
arg.add_argument("--chrome")
arg.add_argument("--headed", action="store_true", help="Show the real Chrome popup windows in an isolated profile")
arg.add_argument("--report", type=Path, help="Write software measurements and per-event evidence as JSON")
arg.add_argument("--with-audio", action="store_true", help="Audible Windows integration test")
args = arg.parse_args()

with tempfile.TemporaryDirectory(prefix="test-bell-cue-") as temp:
    preview = Path(temp)
    subprocess.run([sys.executable, str(experiment/"build-preview.py"), str(preview)], check=True)
    server = [sys.executable, str(experiment/"player.py"), str(preview), "--port", "0"]
    if not args.with_audio:
        server.append("--dry-run")
    with subprocess.Popen(server, stdout=subprocess.PIPE, text=True) as player:
        try:
            assert player.stdout is not None
            url = player.stdout.readline().split()[0]
            with sync_playwright() as p:
                options = {"args": ["--use-gl=angle", "--use-angle=swiftshader",
                                    "--enable-unsafe-swiftshader"], "headless": not args.headed}
                if args.chrome:
                    options["executable_path"] = args.chrome
                browser = p.chromium.launch(**options)
                browser_version = browser.version
                context = browser.new_context(locale="ja-JP", viewport={"width":1000,"height":680})
                link = context.new_page()
                denied = link.request.post(url+"strike", headers={"Origin":"http://example.invalid"},
                                           data={"type":"bell:strike"})
                assert denied.status == 403
                link.goto(url)
                with link.expect_popup() as ctl:
                    link.locator("#launch").click()
                a = ctl.value
                expect(link.locator("#status")).to_contain_text("接続済み")
                a.evaluate("""() => {
                  window.direct = [];
                  window.unsubscribeBell = ChristmasLiveCue.onBellStrike(cue => {
                    direct.push({ ...cue, immutable: Object.isFrozen(cue),
                      deliveryMs: performance.timeOrigin + performance.now() - cue.detectedAtMs });
                  });
                }""")
                a.locator("#blackStandby").check()
                with a.expect_popup() as proj:
                    a.locator("#launch").click()
                o = proj.value
                expect(a.locator("body")).to_have_attribute("data-state", "ready", timeout=25000)
                a.locator("[data-select-scene=bell]").click()
                expect(a.locator("body")).to_have_attribute("data-deck-scene", "bell", timeout=25000)
                a.keyboard.press("ArrowLeft")
                assert a.evaluate("direct.length") == 0, "A cue while black must not emit a hit"
                a.locator("[data-action=play]").click()
                expect(a.locator("body")).to_have_attribute("data-state", "live")
                a.wait_for_timeout(160)
                assert a.evaluate("direct.length") == 0, "Starting at rest must not emit a hit"
                a.keyboard.press("ArrowLeft")
                expect(link.locator("#status")).to_have_text(re.compile(r"受信 [1-9]\d* 件"), timeout=13000)
                a.keyboard.press("Escape")
                expect(a.locator("body")).to_have_attribute("data-state", "blackout")
                expect(o.locator("#black")).to_be_visible()
                a.wait_for_timeout(120)
                first = a.evaluate("direct")
                assert all(c["type"]=="bell:strike" and c["version"]==1 and
                           c["immutable"] and c["impulseNs"]>0 and
                           c["side"] in ("left","right") for c in first)
                assert first[0]["simulationTimeSec"]>0
                received_before_black_key = link.locator("#status").inner_text()
                a.keyboard.press("ArrowRight")
                a.wait_for_timeout(650)
                assert a.evaluate("direct.length") == len(first), "Esc must stop further events"
                expect(link.locator("#status")).to_have_text(received_before_black_key)
                a.keyboard.press("Shift+R")
                a.locator("[data-action=play]").click()
                expect(a.locator("body")).to_have_attribute("data-state", "live")
                a.keyboard.press("ArrowRight")
                a.wait_for_function("(prev)=>direct.length>prev", arg=len(first), timeout=13000)
                a.keyboard.press("Escape")
                cues = a.evaluate("direct")
                assert [c["sequence"] for c in cues]==list(range(1, len(cues)+1))
                assert cues[len(first)]["side"] != first[0]["side"]
                a.evaluate("unsubscribeBell()")
                a.keyboard.press("Shift+R")
                a.locator("[data-action=play]").click()
                a.keyboard.press("ArrowLeft")
                expect(link.locator("#status")).to_contain_text(f"受信 {len(cues)+1} 件", timeout=13000)
                assert a.evaluate("direct.length")==len(cues)
                a.keyboard.press("Escape")
                # Let the final half-second sample complete before ending its process.
                a.wait_for_timeout(650)
                expect(link.locator("#status")).to_contain_text(f"受信 {len(cues)+1} 件")
                browser.close()
            player.terminate()
            raw, _ = player.communicate(timeout=6)
            logs = [json.loads(line) for line in raw.splitlines() if line.startswith("{")]
            assert len(logs)>len(cues), logs
            assert sorted(set(c["sequence"] for c in logs))==list(range(1,len(logs)+1))
            assert all(l["mode"]==("play-requested" if args.with_audio else "log-only") for l in logs)
            if args.with_audio:
                assert all(l["playRequestedAtMs"] is not None and l["playCallDurationMs"] >= 0
                           and l["eventToPlayRequestMs"] is not None for l in logs)
            else:
                assert all(l["playRequestedAtMs"] is None and l["playCallDurationMs"] is None
                           and l["eventToPlayRequestMs"] is None for l in logs)
            def spread(vals):
                vals=sorted(vals)
                return {"min":round(vals[0],2), "median":round(median(vals),2), "max":round(vals[-1],2)}
            summary = {"eventCount":len(logs),"mode":logs[0]["mode"],
                  "callbackSampleCount":len(cues),
                  "detectionToCallbackMs":spread([c["deliveryMs"] for c in cues]),
                  "detectionToSeparateProcessMs":spread([l["eventToReceiveMs"] for l in logs])}
            if args.with_audio:
                summary["detectionToPlayRequestMs"] = spread([l["eventToPlayRequestMs"] for l in logs])
                summary["playCallDurationMs"] = spread([l["playCallDurationMs"] for l in logs])
            if args.report:
                args.report.parent.mkdir(parents=True, exist_ok=True)
                args.report.write_text(json.dumps({
                    "recordedAtUtc": datetime.now(timezone.utc).isoformat(),
                    "platform": platform.platform(), "python": platform.python_version(),
                    "playwright": version("playwright"), "chrome": browser_version,
                    "headed": args.headed, "withAudio": args.with_audio,
                    "summary": summary, "receiverEvents": logs, "callbacks": cues,
                    "audibilityVerified": False, "projectionSyncVerified": False,
                    "measurementScope": "Detection to callback/receiver and successful asynchronous PlaySound return; no acoustic onset or projection timing measured. Cross-process intervals use wall clocks."
                }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(summary))
        finally:
            if player.poll() is None:
                player.kill()
                player.wait(timeout=6)
