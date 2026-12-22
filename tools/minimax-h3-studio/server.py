#!/usr/bin/env python3
"""
Local Consolidation Bridge for Rooftop Words (MiniMax H3 + ComfyUI + ElevenLabs).
Zero third-party dependencies — runs with Python 3.9+ standard library only.

Usage:
  cp .env.example .env
  python3 server.py
  Open http://127.0.0.1:8787
"""

import base64
import json
import mimetypes
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
AUDIO_DIR = OUTPUT_DIR / "audio"
MANIFEST_PATH = OUTPUT_DIR / "cutscene_manifest.json"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)


def load_dotenv(path: Path) -> dict:
    env = {}
    if not path.exists():
        return env
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


DOTENV = load_dotenv(BASE_DIR / ".env")


def cfg(key: str, default: str = "") -> str:
    return os.environ.get(key) or DOTENV.get(key) or default


COMFYUI_URL = cfg("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
PORT = int(cfg("PORT", "8787"))


class BridgeHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[h3-studio] {self.address_string()} {fmt % args}")

    def _send_cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self._send_cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0"))
        return self.rfile.read(length) if length > 0 else b""

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors()
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/status":
            comfy_ok = False
            comfy_info = {}
            try:
                req = urllib.request.Request(f"{COMFYUI_URL}/system_stats", method="GET")
                with urllib.request.urlopen(req, timeout=2.5) as resp:
                    comfy_ok = resp.status == 200
                    comfy_info = json.loads(resp.read().decode("utf-8"))
            except Exception as exc:
                comfy_info = {"error": str(exc)}

            self._send_json(200, {
                "bridge": "ok",
                "comfyuiUrl": COMFYUI_URL,
                "comfyuiConnected": comfy_ok,
                "comfyuiStats": comfy_info,
                "elevenlabsConfigured": bool(cfg("ELEVENLABS_API_KEY")),
                "elevenlabsModel": cfg("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2"),
            })
            return

        if path == "/api/manifest":
            if MANIFEST_PATH.exists():
                data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            else:
                data = {"cutscenes": []}
            self._send_json(200, data)
            return

        # Proxy GET /api/comfy/<subpath> -> COMFYUI_URL/<subpath>
        if path.startswith("/api/comfy/"):
            sub = path[len("/api/comfy"):]
            if parsed.query:
                sub += "?" + parsed.query
            self._proxy_comfy("GET", sub, None, None)
            return

        # Serve generated audio files
        if path.startswith("/output/"):
            rel = path[len("/output/"):]
            target = (OUTPUT_DIR / rel).resolve()
            if not str(target).startswith(str(OUTPUT_DIR.resolve())) or not target.is_file():
                self.send_error(404, "File not found")
                return
            mime, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(200)
            self._send_cors()
            self.send_header("Content-Type", mime or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        # Serve static frontend files
        rel_path = "index.html" if path in ("/", "") else path.lstrip("/")
        file_path = (BASE_DIR / rel_path).resolve()
        if not str(file_path).startswith(str(BASE_DIR.resolve())) or not file_path.is_file():
            self.send_error(404, "Not found")
            return
        mime, _ = mimetypes.guess_type(str(file_path))
        content = file_path.read_bytes()
        self.send_response(200)
        self._send_cors()
        self.send_header("Content-Type", mime or "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/elevenlabs/tts":
            self._handle_elevenlabs_tts()
            return

        if path == "/api/manifest":
            raw = self._read_body()
            try:
                entry = json.loads(raw.decode("utf-8"))
                data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {"cutscenes": []}
                data["cutscenes"] = [c for c in data["cutscenes"] if c.get("id") != entry.get("id")]
                data["cutscenes"].append(entry)
                MANIFEST_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                self._send_json(200, {"saved": True, "count": len(data["cutscenes"])})
            except Exception as exc:
                self._send_json(400, {"error": str(exc)})
            return

        if path.startswith("/api/comfy/"):
            sub = path[len("/api/comfy"):]
            if parsed.query:
                sub += "?" + parsed.query
            raw = self._read_body()
            ctype = self.headers.get("Content-Type")
            self._proxy_comfy("POST", sub, raw, ctype)
            return

        self._send_json(404, {"error": "Unknown endpoint"})

    def _proxy_comfy(self, method: str, subpath: str, body, content_type):
        url = f"{COMFYUI_URL}{subpath}"
        headers = {}
        if content_type:
            headers["Content-Type"] = content_type
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
                self.send_response(resp.status)
                self._send_cors()
                self.send_header("Content-Type", resp.headers.get("Content-Type", "application/json"))
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            err_body = e.read()
            self.send_response(e.code)
            self._send_cors()
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(err_body)))
            self.end_headers()
            self.wfile.write(err_body)
        except Exception as exc:
            self._send_json(502, {"error": f"ComfyUI unreachable at {COMFYUI_URL}: {exc}"})

    def _handle_elevenlabs_tts(self):
        api_key = cfg("ELEVENLABS_API_KEY")
        if not api_key:
            self._send_json(400, {"error": "ELEVENLABS_API_KEY is not set in local .env"})
            return
        try:
            payload = json.loads(self._read_body().decode("utf-8"))
            voice_id = payload.get("voiceId", "").strip()
            text = payload.get("text", "").strip()
            line_id = payload.get("lineId") or f"line_{int(time.time())}"
            model_id = payload.get("modelId") or cfg("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
            stability = float(payload.get("stability", 0.45))
            similarity = float(payload.get("similarity", 0.80))
            style = float(payload.get("style", 0.35))
            if not voice_id or not text:
                self._send_json(400, {"error": "voiceId and text are required"})
                return

            url = f"https://api.elevenlabs.io/v1/text-to-speech/{urllib.parse.quote(voice_id)}/with-timestamps"
            req_body = json.dumps({
                "text": text,
                "model_id": model_id,
                "voice_settings": {
                    "stability": stability,
                    "similarity_boost": similarity,
                    "style": style,
                    "use_speaker_boost": True
                }
            }).encode("utf-8")

            req = urllib.request.Request(
                url,
                data=req_body,
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                result = json.loads(resp.read().decode("utf-8"))

            audio_b64 = result.get("audio_base64", "")
            alignment = result.get("alignment") or {}
            safe_id = "".join(ch for ch in line_id if ch.isalnum() or ch in ("_", "-")) or "line"
            mp3_path = AUDIO_DIR / f"{safe_id}.mp3"
            ts_path = AUDIO_DIR / f"{safe_id}.timestamps.json"
            mp3_path.write_bytes(base64.b64decode(audio_b64))
            ts_path.write_text(json.dumps({"lineId": safe_id, "text": text, "alignment": alignment}, ensure_ascii=False, indent=2), encoding="utf-8")

            self._send_json(200, {
                "lineId": safe_id,
                "audioUrl": f"/output/audio/{safe_id}.mp3",
                "timestampsUrl": f"/output/audio/{safe_id}.timestamps.json",
                "alignment": alignment,
            })
        except urllib.error.HTTPError as e:
            self._send_json(e.code, {"error": e.read().decode("utf-8", errors="replace")})
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})


if __name__ == "__main__":
    print(f"Rooftop Words MiniMax H3 Studio running at http://127.0.0.1:{PORT}")
    print(f"ComfyUI target: {COMFYUI_URL}")
    print(f"ElevenLabs key configured: {bool(cfg('ELEVENLABS_API_KEY'))}")
    ThreadingHTTPServer(("127.0.0.1", PORT), BridgeHandler).serve_forever()
