# Slide notes: what each slide means and how to talk about it

Don't memorize a script. For each slide, learn the **one key idea**, then explain it in your own words using the points below. If you get lost, go back to the key idea.

Target: about 8 minutes, plus questions.

---

## 1. Cover: "Teaching language models to see" (≈20 s)

**Key idea:** Today you'll learn how an AI can understand images, and you'll see it working live.

**What to say**
- Introduce yourself and the plan: what multimodal AI is, how it works, a live demo, then use cases and limits.
- Point at the grid of squares on the right. To a model, an image is a grid of small patches. You'll explain that on slide 3.

**Transition:** "First, what does *multimodal* even mean?"

---

## 2. A modality is a type of data (≈1 min)

**Key idea:** A vision-language model (VLM) takes an image plus text and answers in text. It's "an LLM that can see."

**What to say**
- *Modality* = a type of data: text, images, audio, video.
- A normal LLM (like the chat you already use) only understands text. A **multimodal** model understands more than one type.
- The most common kind is the **VLM**: image + question in, text answer out. That's the equation on the slide.
- It's not a separate product. Claude, GPT and Gemini all do this. There are also open models (LLaVA, Qwen-VL, PaliGemma) you can run yourself.

**Why it matters:** Lots of company information lives in images that a text-only model can't read: screenshots, scanned PDFs, charts, photos.

**Transition:** "So how does a language model look at a picture?"

---

## 3. Inside a vision-language model (≈1.5 min) ⭐ most important slide

**Key idea:** The image gets turned into tokens, the same kind of thing as words, so the LLM can read the image and your question together.

**Walk through the boxes left to right:**
1. **Image.** The picture is cut into small squares called **patches** (for example 16×16 pixels). A 224×224 image becomes 14×14 = 196 patches.
2. **Vision encoder.** A neural network (usually a **ViT, Vision Transformer**) turns each patch into a list of numbers (a *vector*) that describes what's in it: edges, colors, shapes, text, objects.
3. **Projector.** A small network that "translates" those vectors into the same format the LLM uses for words. After this step, each patch looks to the LLM like a word, a **visual token**.
4. **LLM.** Gets one long sequence: the visual tokens plus the **text tokens** of your question (box below). Its *attention* mechanism lets every word in the question "look at" every patch of the image. That's how it can answer "what does the blue bar mean?"
5. **Answer.** It generates text, the same way any LLM writes a reply.

**Analogy (bottom of slide):** eyes (encoder) → translator (projector) → brain (LLM).

**If someone asks**
- *"Is it doing OCR first?"* No separate OCR step. It reads the text directly from the patches, the same way it understands everything else in the image.
- *"Why tokens?"* LLMs only work on sequences of tokens. Turning the image into tokens lets one model handle both.

**Transition:** "But how does it learn to connect pictures and words?"

---

## 4. Two training steps (≈1 min)

**Key idea:** First it learns which images match which descriptions, then it learns to follow instructions about images.

**What to say**
1. **Pre-training.** The model is shown huge numbers of images with their captions (from the internet). With a method like **CLIP**, it learns to put an image and its correct caption *close together* and wrong pairs *far apart*. After this, "a photo of a dog" and an actual dog photo mean the same thing to it.
2. **Instruction tuning.** Then it's trained on examples like *image + "what's wrong with this chart?" → a good answer*. That turns it from "can describe an image" into "can do what I ask about an image": read, compare, extract, explain.

**Result:** One model that reads, looks and reasons in the same context.

**Transition:** "Enough theory. Let me show it."

---

## 5. Live demo: Ask an Image (≈3 min)

**Key idea:** Image + question in, answer out, running on your laptop.

**Before the talk:** `./run.sh` is running, the browser is open at `http://localhost:8000`, and you've already tested one question.

**Do this**
1. **Chart.** Drop `samples/bar-chart.png` (or a real company chart) → click **Explain chart** → **Ask Claude**.
   - Say: *"It's not reading numbers from a spreadsheet. It's reading pixels, like we do."*
2. **Screenshot → JSON.** Press ⌘⇧⌃4 and select a table, ticket or dashboard, then press ⌘V in the page → **To JSON** → Ask.
   - Say: *"A picture just became structured data a program can use. That's an automation building block."*
3. **Webcam (only if you have time).** **Use webcam** → hold up an object or a handwritten note → **Take photo** → **Describe**.

**While it's loading,** point at the line under the answer: **input tokens**. *"See this number? The image became tokens, just like I explained on slide 3."*

**If something fails:** stay calm and show a screenshot of a good answer you saved earlier.

**Transition:** "And here's all the code that makes that work."

---

## 6. One API call, two content blocks (≈45 s)

**Key idea:** The whole "multimodal" part is a single API request with two blocks: an image and a text.

**What to say**
- Point at the code. The message has a `content` list with:
  - an **image** block: the picture encoded as **base64** (the image file turned into text characters so it can go in a JSON request),
  - a **text** block: the question.
- The model gets both at the same time and answers in text.
- The three steps on the right are the flow:
  1. The **browser** shrinks big images (max 1568 px) and converts them to base64. Smaller images use fewer tokens, so they're faster and cheaper.
  2. The **Python server** (`app.py`) sends that one request to Claude.
  3. **Claude** answers, and the page shows the time and tokens used.
- The whole app is about 150 lines of Python plus a small web page.

**If someone asks**
- *"Why `beta`?"* It turns on an automatic fallback: if a safety filter declines a request, the API retries it on another model. It's optional.

**Transition:** "So where would we actually use this?"

---

## 7. Use cases (≈45 s)

**Key idea:** Anywhere information is stuck in an image, a VLM can read it.

**Pick 2–3 that matter to your audience. Don't read all six:**
- **Documents.** Invoices, receipts, forms, scanned PDFs.
- **Screenshots → data.** Tables, Jira tickets, dashboards into JSON (what you just showed).
- **Charts.** Summarize a chart and find the main takeaway.
- **UI review.** Spot usability and accessibility issues, write alt text.
- **Support.** A user sends a photo of an error screen and gets help.
- **Field photos.** Quality checks, inventory.

**Transition:** "It's powerful, but not perfect."

---

## 8. Limitations (≈45 s)

**Key idea:** It's very useful, but you still have to verify, protect data and watch cost.

**Talk through the table**
- **Hallucination.** It can confidently describe things that aren't there. Verify anything important.
- **Counting and spatial detail.** "How many people?" or "exactly where is X?" are weak spots.
- **Tiny or blurry text.** Send a sharper image or crop to the part that matters.
- **Privacy.** Screenshots can contain sensitive data, and they're sent to an API. Follow company policy.
- **Cost and latency.** Images are tokens. A rough rule: tokens ≈ width × height ÷ 750, so a 1000×1000 image is about 1,300 tokens. That's why the POC shrinks images.

Being upfront about limits makes the rest of the talk more believable.

**Transition:** "So, to wrap up…"

---

## 9. Takeaway + Questions (≈20 s + Q&A)

**Key idea:** Images become tokens, so one model can see and reason, and with one API call we can add that to any tool.

**What to say**
- Repeat the takeaway in your own words.
- The code is on GitHub: `github.com/mateuslopes92/multimodal-ai`.
- "Questions?"

**Likely questions**
| Question | Short answer |
|---|---|
| Does it just do OCR? | No. It reads text **and** reasons about layout, colors, objects and how they relate. |
| Can it generate images? | Not this kind of model. Generating images uses different models (diffusion models). |
| What about video or audio? | Video is usually handled as a series of frames. Audio needs a speech or audio model. |
| Is our data used for training? | Check the company's agreement with Anthropic. Don't guess. |
| How much does it cost? | It depends on image size and model. Roughly 1,300 input tokens for a 1000×1000 image, and the page shows the exact count for each request. |
| Could we run it locally / offline? | Yes, with open models like LLaVA or Qwen-VL, but they're usually less capable than Claude. |

---

## One-minute version (if you're short on time)

1. A VLM = an LLM that can see: image + text in, text out.
2. The image is cut into patches, encoded into vectors and projected into tokens, and the LLM reads them together with your question.
3. Demo: chart → explanation, screenshot → JSON.
4. In code it's one API call with an image block and a text block.
5. Great for documents, screenshots and charts. Verify outputs, mind privacy and cost.
