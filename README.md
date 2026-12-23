# Ask an Image: Multimodal AI POC

A small local web app that shows **multimodal AI**: you give it an **image** and a **text question**, and a **vision-language model** (Claude) answers in text.

```
 [ image ] ─┐
            ├──►  Claude (vision-language model)  ──►  [ text answer ]
 [ text  ] ─┘
```

Ways to give it an image: drag and drop a file, **paste a screenshot (⌘V)**, or **take a webcam photo**.
Preset questions: Describe · Read text (OCR) · Explain chart · To JSON · Review UI.

## Run it (macOS)

Requirements: Python 3.10+ and access to the Claude API. You can get access in either of two ways:

- **Sign in (easiest):** install the `ant` CLI from the Claude Console (platform.claude.com) and run `ant auth login`. The SDK uses that sign-in automatically, so you need no key or `.env`.
- **API key:** `cp .env.example .env` and put your key in `.env`.

```bash
./run.sh                    # creates .venv, installs deps, opens http://localhost:8000
```

If you'd rather run it by hand:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
.venv/bin/python app.py
```

The app listens only on `127.0.0.1` and has one dependency, the official `anthropic` SDK.

## How it works

| Step | Where | What happens |
|---|---|---|
| 1 | `static/index.html` | The browser reads the image, shrinks it so the long edge is at most 1568px, and turns it into a base64 JPEG |
| 2 | browser → `POST /api/ask` | Sends `{ image, media_type, question }` to the local Python server |
| 3 | `app.py` → `ask_claude()` | Makes **one** Messages API call whose user message has **two content blocks**: an `image` block and a `text` block |
| 4 | Claude | Splits the image into patches, turns them into tokens, and reasons over those tokens together with the text tokens |
| 5 | back to the browser | Shows the answer, the latency, and the token counts (the image counts as input tokens too) |

This is the whole multimodal part (`app.py`):

```python
client.beta.messages.create(
    model="claude-opus-5-5",
    messages=[{
        "role": "user",
        "content": [
            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64}},
            {"type": "text",  "text": "What does this chart show?"},
        ],
    }],
    ...
)
```

Notes:
- `effort: "low"` keeps answers fast for a live demo.
- `fallbacks: "default"`: if a safety classifier declines the request, the API retries it on a fallback model inside the same call.

## Files

```
app.py              # Python server + the Claude call (~150 lines)
static/index.html   # UI: upload / paste / webcam, presets, answer panel
samples/            # example images for the demo
run.sh              # one-command start
PRESENTATION.md     # talk outline, demo script, how to explain it
presentation/
  slides.html       # the slide deck: open in a browser (←/→ move, N notes, F fullscreen)
  SLIDE_NOTES.md    # what each slide means and how to explain it
```

## Reference
- Vision-language model: https://en.wikipedia.org/wiki/Vision-language_model
- Claude vision docs: https://platform.claude.com/docs/en/build-with-claude/vision
