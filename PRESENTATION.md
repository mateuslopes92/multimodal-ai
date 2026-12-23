# Multimodal AI: talk guide (5–10 min)

## Timing

| Time | Section |
|---|---|
| 0:00–1:00 | What "multimodal" means |
| 1:00–3:00 | How a vision-language model (VLM) works |
| 3:00–7:00 | **Live demo** (POC) |
| 7:00–8:30 | Use cases + limitations |
| 8:30–10:00 | Wrap-up / Q&A |

---

## 1. What is multimodal AI? (≈1 min)

- A **modality** is a type of data: text, images, audio, video.
- **Multimodal AI** takes in (and sometimes puts out) more than one modality.
- A **vision-language model (VLM)** is the most common kind: **image + text in → text out**.
- Examples: Claude, GPT-4o/GPT-5, Gemini, and open models such as LLaVA, Qwen-VL, and PaliGemma.

> One-liner: *"An LLM that can see."*

## 2. How a VLM works (≈2 min)

```
image ──► Vision encoder (e.g. ViT) ──► Projector ──┐
                                                     ├──► LLM ──► text answer
text  ──► Tokenizer ─────────────────────────────────┘
```

Explain it in three steps:

1. **Vision encoder.** The image is cut into small **patches** (e.g. 16×16 px). A Vision Transformer turns each patch into a vector, so a picture becomes a sequence of "visual tokens".
2. **Projector / adapter.** A small network maps those visual vectors into the **same embedding space** the language model uses for words. Now the image "speaks the LLM's language".
3. **LLM.** The visual tokens and the text tokens go into the transformer **as one sequence**. Attention lets each word look at each image patch, which is how it can answer "what does the red bar mean?"

How they're trained (from the Wikipedia reference):
- **Pre-training** on large sets of image–caption pairs. Contrastive methods like **CLIP** learn to match images with their descriptions.
- **Instruction tuning** on image + question → answer examples, so the model follows instructions about images.

Analogy if you need one: *"The vision encoder is the eyes, the projector is a translator, and the LLM is the brain that reasons and talks."*

## 3. Live demo (≈4 min)

**Before the talk:** run `./run.sh`, open http://localhost:8000, and send one test question so you know the key and network work. Keep a screenshot of a good answer as a backup.

Do three short demos, each with a different "wow":

1. **Chart understanding.** Drop `samples/bar-chart.png` (or a real chart from a company deck) → **Explain chart**.
   - *Say:* "It isn't reading numbers from a file. It's reading pixels, like we do."
2. **Screenshot → structured data.** Take a screenshot (⌘⇧⌃4) of a table, invoice, Jira ticket, or dashboard, paste it with ⌘V, then click **To JSON**.
   - *Say:* "Unstructured image → structured data a program can use. That's an automation building block."
3. **Webcam (optional, crowd-pleaser).** Click **Use webcam**, hold up an object or a handwritten note, take a photo, and click **Describe** or **Read text**.

While the answer loads, point at the footer: **input tokens**. *"The image was turned into tokens, so the model sees it the same way it sees words. That's the core idea of a VLM."*

### Explaining the code (≈30 sec, show `app.py`)

> "The whole multimodal part is one API call. The user message has two blocks: an **image** block with the picture as base64, and a **text** block with my question. The model gets both in the same context and answers in text. The rest is a tiny web page."

## 4. Use cases and limitations (≈1.5 min)

**Use cases**
- Document processing: invoices, receipts, forms, scanned PDFs (OCR + understanding)
- Turning screenshots, dashboards, and charts into summaries or JSON
- UI/UX review and accessibility (alt text)
- Support: "here's a photo of my error screen"
- Quality inspection, inventory, and field photos

**Limitations (say these; it builds trust)**
- **Hallucination.** It can describe things that aren't there, so verify important outputs.
- **Exact counting and fine spatial detail** (e.g. "how many people?", precise positions) can be weak.
- **Very small or low-resolution text** is harder to read.
- **Privacy.** Images go to an API, so follow company data policy for screenshots.
- **Cost and latency.** Images use tokens, which is why the POC shrinks them first.

## 5. Wrap-up (one sentence)

> "Multimodal models turn images into the same kind of tokens as text, so one model can see and reason. With a single API call we can add 'eyes' to any internal tool."

---

## Likely questions

- **"Does it really understand, or just do OCR?"** It does both. It reads text and also reasons about layout, colors, objects, and relationships (e.g. which bar is the highest and why it matters).
- **"Can it generate images?"** Not this one. A VLM gives text out. Image *generation* uses different models (diffusion models).
- **"Video / audio?"** Video is usually handled as a sequence of frames. Audio needs a speech model or an audio-capable model.
- **"Is our data used for training?"** Point to the company's Anthropic agreement or data policy. Don't guess.
- **"How many tokens is an image?"** About `(width × height) / 750`. A 1000×1000 image is roughly 1,300 tokens.
