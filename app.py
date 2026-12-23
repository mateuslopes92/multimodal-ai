"""
Multimodal AI POC - "Ask an image"

A tiny local web app: you give it an IMAGE (upload, paste a screenshot, or take a
webcam photo) plus a TEXT question, and a vision-language model (Claude) answers.

Only one dependency: the official `anthropic` SDK. The web server is Python's
built-in http.server, so there is nothing else to install.

Run:
    export ANTHROPIC_API_KEY=sk-ant-...      (or put it in a .env file)
    python app.py
    open http://localhost:8000
"""

import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import anthropic

ROOT = Path(__file__).parent
MODEL = "claude-opus-5-5"
PORT = int(os.environ.get("PORT", "8000"))
ALLOWED_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}

SYSTEM_PROMPT = (
    "You are a helpful assistant in a live demo of multimodal AI. "
    "The user sends one image and a question about it. Answer based on what you "
    "actually see in the image. Be concise (a short paragraph or a few bullets) "
    "unless the user asks for a specific format such as JSON."
)


def load_dotenv() -> None:
    """Read KEY=VALUE lines from .env (if present) without extra dependencies."""
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_dotenv()
client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY if set, otherwise your `ant auth login` sign-in


def ask_claude(image_b64: str, media_type: str, question: str) -> dict:
    """The whole 'multimodal' part: one request with an image block + a text block."""
    started = time.time()
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        output_config={"effort": "low"},  # low effort = faster answers for a live demo
        # If a safety classifier declines, the API retries on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[
            {
                "role": "user",
                "content": [
                    # 1) the IMAGE - sent as base64 bytes
                    {
                        "type": "image",
                        "source": {"type": "base64", "media_type": media_type, "data": image_b64},
                    },
                    # 2) the TEXT - the user's question
                    {"type": "text", "text": question},
                ],
            }
        ],
    )

    if response.stop_reason == "refusal":
        answer = "The model declined to answer this request."
    else:
        answer = "".join(b.text for b in response.content if b.type == "text")

    return {
        "answer": answer,
        "model": response.model,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "seconds": round(time.time() - started, 2),
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload).encode(), "application/json")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, (ROOT / "static" / "index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(404, b"Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/ask":
            return self._send(404, b"Not found", "text/plain")
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            image_b64, media_type = data["image"], data["media_type"]
            question = (data.get("question") or "").strip() or "Describe this image."
            if media_type not in ALLOWED_TYPES:
                return self._json(400, {"error": f"Unsupported image type: {media_type}"})
            self._json(200, ask_claude(image_b64, media_type, question))
        except (KeyError, json.JSONDecodeError):
            self._json(400, {"error": "Request must include 'image' and 'media_type'."})
        except anthropic.AuthenticationError:
            self._json(401, {"error": "Invalid or missing ANTHROPIC_API_KEY."})
        except anthropic.RateLimitError:
            self._json(429, {"error": "Rate limited - wait a few seconds and try again."})
        except anthropic.APIStatusError as e:
            self._json(502, {"error": f"API error {e.status_code}: {e.message}"})
        except anthropic.APIConnectionError:
            self._json(502, {"error": "Could not reach the Claude API (network/proxy?)."})

    def log_message(self, fmt, *args):  # quieter console
        print(f"[{self.log_date_time_string()}] {fmt % args}")


if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No ANTHROPIC_API_KEY set: using your `ant auth login` sign-in (run it if requests fail).")
    print(f"Multimodal POC running at http://localhost:{PORT}  (model: {MODEL})")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
