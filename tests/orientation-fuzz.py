"""Seeded operator sequences against the built app; no requests beyond launching the app."""
from pathlib import Path
import argparse
import json
import random
import tempfile
from zipfile import ZipFile
from playwright.sync_api import sync_playwright, expect

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("app", type=Path, help="Packaged ZIP or a checked copy of the app's HTML")
parser.add_argument("--chrome", help="Use the specified Chrome/Chromium instead of Playwright's Chromium")
parser.add_argument("--seeds", type=int, nargs="+", default=[37, 94, 831, 20261203])
parser.add_argument("--steps", type=int, default=24)
parser.add_argument("--screens", type=Path)
args = parser.parse_args()

SCENES = ("snow", "holly", "bell")
PHASES = ("ready", "live", "paused", "blackout")
MATRICES = ("none", "matrix(-1, 0, 0, 1, 0, 0)", "matrix(1, 0, 0, -1, 0, 0)",
            "matrix(-1, 0, 0, -1, 0, 0)")

def run(browser, url, seed, steps):
    rng = random.Random(seed)
    lang = "ja" if seed % 2 else "en"
    trace = []
    counts = {"lockedInputs":0, "unlockedFlips":0, "reopens":0, "blackouts":0}
    with browser.new_context(locale="ja-JP" if lang=="ja" else "en-US",
                             viewport={"width":1100,"height":660}) as context:
        a = context.new_page()
        a.goto(url+"?lang="+lang)
        expect(a.locator("#launch")).to_be_visible()
        a.locator("#blackStandby").check()
        def launch(selector):
            with a.expect_popup(timeout=14000) as popup:
                a.locator(selector).click(timeout=12000)
            return popup.value

        o = launch("#launch")
        flip = a.locator('button[data-map-key="0"]')
        play = a.locator('button[data-action="play"]')
        mode, phase, scene = 0, "ready", "holly"

        def verify():
            expect(a.locator("body")).to_have_attribute("data-state", phase, timeout=28000)
            expect(a.locator("body")).to_have_attribute("data-deck-scene", scene)
            expect(o.locator("html")).to_have_attribute("data-output-orientation", str(mode))
            assert o.locator("iframe.active").evaluate("(f)=>getComputedStyle(f).transform") == MATRICES[mode]
            black = phase in ("ready", "blackout")
            assert o.locator("#black").evaluate("(e)=>!e.hidden") == black
            assert flip.is_enabled() == black
            assert a.locator("body").evaluate("(e)=>getComputedStyle(e).transform") == "none"

        def press(page, key):
            page.bring_to_front()
            page.keyboard.press(key)

        def step(action):
            nonlocal o, mode, phase, scene
            trace.append([action, mode, phase, scene])
            black = phase in ("ready", "blackout")
            if action in ("flip-operator", "flip-output", "hold-zero", "flip-click"):
                if action == "flip-click":
                    if black:
                        flip.click(timeout=12000)
                elif action == "hold-zero":
                    a.bring_to_front()
                    for _ in range(5):
                        a.keyboard.down("0")
                    a.keyboard.up("0")
                else:
                    press(a if action=="flip-operator" else o, "0")
                if black:
                    mode = (mode+1)%4
                    counts["unlockedFlips"] += 1
                else:
                    counts["lockedInputs"] += 1
            elif action == "f2":
                press(rng.choice([a,o]), "F2")
            elif action == "modified-zero":
                press(rng.choice([a,o]), "Shift+0")
            elif action == "blackout":
                press(a,"Escape")
                phase = "blackout"
                counts["blackouts"] += 1
            elif action == "play":
                play.click(timeout=12000)
                phase = "paused" if phase=="live" else "live"
            elif action.startswith("scene-"):
                next_scene = action.removeprefix("scene-")
                # In the application a scene switch from pause returns to black.
                if next_scene != scene:
                    a.locator(f'[data-select-scene="{next_scene}"]').click(timeout=12000)
                    scene = next_scene
                    if phase == "paused":
                        phase = "blackout"
            elif action == "reopen":
                o.close()
                expect(a.locator("#reloadOperator")).to_be_visible(timeout=14000)
                o = launch("#reloadOperator")
                phase, scene = "ready","holly"
                counts["reopens"] += 1
            verify()

        try:
            verify()
            # Guaranteed checks in addition to randomized order: startup, two locked phases, and reopen.
            for action in ("flip-operator","play","hold-zero","play","flip-output",
                           "blackout","flip-click","reopen","play","blackout"):
                step(action)
            pool = ["flip-operator","flip-output","flip-click","hold-zero","f2","modified-zero",
                    "play","play","blackout","scene-snow","scene-holly","scene-bell"]
            for _ in range(steps):
                step(rng.choice(pool))
        except Exception:
            trace_log = {"seed": seed, "lang":lang, "steps":trace}
            print(json.dumps(trace_log), flush=True)
            if args.screens:
                args.screens.mkdir(parents=True, exist_ok=True)
                for tag, page in (("operator",a),("output",o)):
                    try:
                        page.screenshot(path=str(args.screens/f"seed-{seed}-{tag}.png"),timeout=3000)
                    except Exception:
                        pass
            raise
        return {"seed":seed, "lang":lang,"steps":len(trace),**counts}

with tempfile.TemporaryDirectory(prefix="cue-release-") as td:
    if args.app.suffix.lower()==".zip":
        path = Path(td)/"Start.html"
        with ZipFile(args.app) as z:
            for name in ("Start.html","LeafLighting.js"):
                (Path(td)/name).write_bytes(z.read(f"Christmas-Live-Cue/{name}"))
    else:
        path = args.app
    with sync_playwright() as p:
        opts={"args":["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader",
                       "--disable-background-timer-throttling","--disable-renderer-backgrounding"]}
        if args.chrome:
            opts["executable_path"]=args.chrome
        browser=p.chromium.launch(**opts)
        for seed in args.seeds:
            print(json.dumps(run(browser,path.resolve().as_uri(),seed,args.steps)),flush=True)
        browser.close()
