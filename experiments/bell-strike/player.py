"""Optional localhost receiver. Windows plays a WAV; --dry-run logs without audio."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from math import exp, isfinite, pi, sin
import os
from pathlib import Path
import secrets
import struct
import tempfile
from threading import Lock
import time
import wave

HERE = Path(__file__).resolve().parent

def demo_wave():
    rate = 22050
    raw = io.BytesIO()
    with wave.open(raw, "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        samples = []
        for i in range(rate // 2):
            t = i / rate
            v = sum(gain * exp(-decay*t) * sin(2*pi*f*t)
                    for f, decay, gain in [(535, 7, .38), (856, 11, .22),
                                             (1210, 16, .17), (1733, 23, .09)])
            v *= min(1, t / .004) * min(1, (.5-t) / .03)
            samples.append(int(8300*v))
        out.writeframes(struct.pack(f'<{len(samples)}h', *samples))
    return raw.getvalue()

def valid(cue):
    return (isinstance(cue, dict) and cue.get("type") == "bell:strike" and
            type(cue.get("version")) is int and cue["version"] == 1 and
            type(cue.get("sequence")) is int and 0 < cue["sequence"] < 2**53 and
            cue.get("side") in ("left", "right") and
            all(type(cue.get(k)) in (int, float) and 0 <= cue[k] < 1e16 and isfinite(cue[k])
                for k in ("simulationTimeSec", "detectedAtMs", "impulseNs")))

def serve(preview, wav_path, port, dry_run):
    if not dry_run:
        if os.name != "nt":
            raise SystemExit("WAV playback currently uses Windows winsound; use --dry-run to inspect signals.")
        import winsound
    pages = {"/": (HERE/"player.html").read_bytes(),
             "/Start.html": (preview/"Start.html").read_bytes(),
             "/LeafLighting.js": (preview/"LeafLighting.js").read_bytes()}
    token = secrets.token_urlsafe(24)
    pages["/"] = pages["/"].replace(b"__TOKEN__", token.encode("ascii"))
    lock = Lock()

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def setup(self):
            super().setup()
            self.connection.settimeout(5)

        def log_message(self, *_):
            pass

        def reply(self, status, body=b"", mime="text/plain; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if body:
                self.wfile.write(body)

        def do_GET(self):
            if self.headers.get("Host") != origin.removeprefix("http://"):
                return self.reply(403)
            route = self.path.partition("?")[0]
            if route not in pages:
                return self.reply(404)
            return self.reply(200, pages[route],
                "text/javascript; charset=utf-8" if route.endswith(".js") else "text/html; charset=utf-8")

        def do_POST(self):
            if (self.path != "/strike" or self.headers.get("Host") != origin.removeprefix("http://")
                    or self.headers.get("Origin") != origin or self.headers.get("X-Cue-Token") != token):
                self.close_connection = True
                return self.reply(403)
            if self.headers.get_content_type() != "application/json":
                self.close_connection = True
                return self.reply(415)
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 1024:
                    self.close_connection = True
                    return self.reply(413)
                cue = json.loads(self.rfile.read(size))
            except (ValueError, OSError, RecursionError):
                self.close_connection = True
                return self.reply(400)
            if not valid(cue):
                return self.reply(400)
            received = time.time_ns() / 1e6
            with lock:
                play_call_ms = None
                try:
                    if not dry_run:
                        play_started = time.perf_counter_ns()
                        winsound.PlaySound(str(wav_path), winsound.SND_FILENAME |
                                           winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                        play_call_ms = (time.perf_counter_ns() - play_started) / 1e6
                except RuntimeError:
                    return self.reply(503)
                requested = time.time_ns() / 1e6
                print(json.dumps({"sequence": cue["sequence"], "side": cue["side"],
                    "impulseNs": cue["impulseNs"], "receivedAtMs": received,
                    "detectedAtMs": cue["detectedAtMs"],
                    "eventToReceiveMs": round(received-cue["detectedAtMs"], 2),
                    "playRequestedAtMs": None if dry_run else requested,
                    "eventToPlayRequestMs": None if dry_run else round(requested-cue["detectedAtMs"], 3),
                    "playCallDurationMs": None if dry_run else round(play_call_ms, 3),
                    "mode": "log-only" if dry_run else "play-requested"}), flush=True)
            return self.reply(204)

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        origin = f"http://127.0.0.1:{server.server_port}"
        print(origin + "/" + ("  [log only]" if dry_run else ""), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("--wav", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="bell-cue-") as tmp:
        sample = args.wav.resolve() if args.wav else Path(tmp)/"demo.wav"
        if not args.wav:
            sample.write_bytes(demo_wave())
        with wave.open(str(sample), "rb") as f:
            if not f.getnframes():
                parser.error("The sample must contain PCM audio end to end.")
        serve(args.preview.resolve(), sample, args.port, args.dry_run)

if __name__ == "__main__":
    main()
