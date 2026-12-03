"""Create a local preview from the released package without changing its ZIP."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import json

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "Christmas-Live-Cue/"
MARKER = 'window.__pack=createPack('

def replace_one(source, old, new):
    if source.count(old) != 1:
        raise ValueError("The release changed. Recheck this insertion: " + old[:100])
    return source.replace(old, new, 1)

def build(out):
    with ZipFile(ROOT / "Christmas-Live-Cue.zip") as z:
        page = z.read(PREFIX + "Start.html").decode("utf-8")
        leaf = z.read(PREFIX + "LeafLighting.js")
    i = page.index(MARKER) + len(MARKER)
    assets, n = json.JSONDecoder().raw_decode(page[i:])
    physics = assets["scenes/bell/physics.mjs"]
    physics = replace_one(physics, "constructor(p={}){super(p);this.energyLimit",
        "constructor(p={},onStrike=null){super(p);this.onStrike=onStrike;this.energyLimit")
    physics = replace_one(physics, "export class PerformanceBell extends Bell {",
        """export class PerformanceBell extends Bell {
 impact() {
  const event=super.impact();
  if(event&&this.onStrike)this.onStrike(event);
  return event;
 }""")
    assets["scenes/bell/physics.mjs"] = physics
    bell = assets["scenes/bell/app.mjs"]
    bell = replace_one(bell, "let b=new PerformanceBell,",
        """// The active projection reports from the collision step, independently of painting.
const reportStrike = event => {
 if(suiteActive&&!paused)window.__pack?.reportBellStrike?.(event, performance.timeOrigin+performance.now());
};
const createBell = () => new PerformanceBell({}, reportStrike);
let b=createBell(),""")
    bell = replace_one(bell, "b=new PerformanceBell;real=0", "b=createBell();real=0")
    assets["scenes/bell/app.mjs"] = bell
    api = (Path(__file__).parent / "strike-api.js").read_text(encoding="utf-8")
    tail = page[i+n:]
    tail = replace_one(tail, 'window.__pack.assets["operator-window.js"]',
        api + '\nwindow.__pack.assets["operator-window.js"]')
    packed = json.dumps(assets, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    out.mkdir(parents=True, exist_ok=True)
    (out / "Start.html").write_bytes((page[:i] + packed + tail).encode("utf-8"))
    (out / "LeafLighting.js").write_bytes(leaf)

if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("destination", type=Path)
    build(arg.parse_args().destination)
