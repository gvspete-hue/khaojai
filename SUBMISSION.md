# Devpost submission — KhaoJai (Nebius AI Builder Hackathon)

Deadline: **2027-03-11 12:00 PST** (2027-03-12 05:00 KST). Fill the placeholders when the repo/video/host exist.

| Field | Value |
|---|---|
| Project name | **KhaoJai** — Thai paperwork, read and sorted |
| Elevator pitch (≤200 chars) | Upload a photo of Thai paperwork. Nemotron 3.5 Super VL on Nebius Token Factory reads it, a Thai calendar engine verifies the Buddhist-Era dates, and Tavily checks the current rules — you get an action plan and .ics reminders. |
| Repository | `https://github.com/gvspete-hue/khaojai` (public, MIT) |
| License | MIT (`LICENSE` at root, detected in GitHub About) |
| Demo video | `(YouTube URL — public, ≤3:00)` |
| Hosted URL | offline preview (no keys): `https://gvspete-hue.github.io/khaojai/` — sample chips load precomputed analyses. Live app: `uvicorn app.main:app` with `NEBIUS_API_KEY` (local run is accepted for local projects; paste a hosted live URL here if deployed) |
| Built with | Python, FastAPI, httpx, pydantic, vanilla JavaScript, Nebius Token Factory, NVIDIA Nemotron 3.5 Super VL, Tavily |
| Partner tools selected | **NVIDIA** (Nemotron 3.5 Super VL), **Tavily** |

---

## About the project

### Inspiration

Thailand runs on paperwork that most of its long-stay foreign residents cannot read: Immigration Bureau receipts (TM.47 90-day reports, TM.30 residence notifications, extension receipts), MEA electricity bills, international-school invoices, bank letters. They are printed in Thai, dated in the Buddhist Era (B.E. 2569 = 2026), and every one of them carries a deadline that costs real money or status if you miss it.

A chat assistant will happily summarize the page — and be confidently off by a year because the year was printed as 2570. We live in Bangkok, so we tested that failure on our own kitchen-table paperwork. KhaoJai is the assistant we wanted: one that reads Thai well **and** treats dates as arithmetic, not vibes.

### What it does

1. Upload a photo of a Thai document (or click one of the three bundled samples).
2. **Extraction** — `nvidia/Nemotron-3.5-Super-VL` on Nebius Token Factory returns strict JSON: document type, verbatim transcription, fields, every date as printed plus its Gregorian value, amounts, key points, actions.
3. **Normalisation** — a deterministic Thai calendar engine re-parses every printed date (Thai digits ๐–๙, Thai and English month names, B.E. 24xx/25xx years, two-digit years, the B.E. 2569 → B.E. 2570 new-year rollover), converts it to Gregorian and **overrules the model** when its date differs. Deadlines are computed against today in Bangkok.
4. **Verification** — Nemotron reads the same photo a second time and returns machine-applicable corrections (`fields.total_raw`, `money.2.amount_thb` …) plus omissions. Corrections are applied by JSON path and shown to the reader ("corrected (was 2569-12-29)").
5. **Rule check** — for known document types, Tavily searches within the issuing authority's domain (immigration.go.th, mea.or.th, …) and Nemotron writes up to three short notes; a note is dropped unless its `source_url` is one of the URLs Tavily actually returned.
6. **Action card** — plain-language summary (English or Korean), checklist with due dates and countdowns ("D-15"), dates table, amounts, verifier notes, uncertainty flags, and the raw transcription.
7. **Reminders & desk** — one click downloads an `.ics` with the deadlines (2-day alarms); documents are saved to a browser-local desk sorted by next deadline. Nothing is stored on the server.

### How we built it

- **Backend**: Python 3.12, FastAPI, httpx (no SDK), pydantic v2. A stateless `/api/analyze` returns `AnalyzeResult`; `/api/ics` builds calendars; `/api/health` reports mode.
- **Nebius Token Factory** is called directly at `https://api.tokenfactory.nebius.com/v1/chat/completions` — three calls per analysis, all to `nvidia/Nemotron-3.5-Super-VL`: extraction, verification, rule-note synthesis. The client retries transient errors, downgrades `response_format` once if a model rejects it, repairs malformed JSON with a second call, and prices each call from the catalog rates for a live cost meter.
- **Deterministic layer**: `app/thai_dates.py` (regex families for ISO, word-month DMY/MDY, numeric DMY, Thai digit translation, month lookup table built from Thai + English names, year resolution for B.E./C.E./2-digit). 24 parsing cases + 8 rejection cases in tests.
- **Tavily**: `POST /search` with `include_domains` per document type, `search_depth=basic`, 4 results; citations are validated against returned URLs.
- **Frontend**: one static page, vanilla JS (no build step), English/Korean i18n, DOM built through `textContent` (model output is never injected as HTML), localStorage desk and ticked-off actions, client-side `.ics` fallback for an offline preview.
- **Demo mode**: when no `NEBIUS_API_KEY` is configured the same pipeline runs on canned fixtures for the three samples — so reviewers (and our own tests) can see every feature, including both kinds of automatic correction, without a key.

### Challenges we ran into

- **Buddhist-Era dates are a trap**: the model converts them most of the time; the failures are silent (a "2569-12-29" that should be 2026-12-29). Fix: the model's `ce` is a claim that the pure-Python engine validates and replaces, and the correction is surfaced to the reader.
- **Two-digit years in a bilingual calendar**: 69 can mean 2569 B.E. (2026) or 2069. We resolve 2-digit years to B.E. 2543–2599 → 2000–2056 C.E. and document the assumption.
- **Thai text shaping for synthetic sample images**: PIL does not shape Thai; we rendered the sample documents in headless Chromium so vowels and tone marks sit correctly — the same way a camera would see a real bill.
- **Citation hallucination**: an unconstrained "rule note" will invent a source. We restrict the search to authority domains and discard any note whose URL is not in the retrieved results.
- **Cost discipline on a $25 credit**: three calls per document with 4k/2k/0.9k token caps keeps a typical analysis at a fraction of a cent; usage is metered and shown.

### Accomplishments we are proud of

- A document agent where the risky part — dates and deadlines — is verified by deterministic code and a second model pass, not left to a single generation.
- Two real error types fixed automatically in the demo samples: an unconverted B.E. year on a bill and a misread total on a school invoice.
- 78 automated tests covering date parsing, ICS output, the Token Factory and Tavily clients (with mocked transports), the pipeline's live and mock paths, and the HTTP API.
- Fully bilingual (English/Korean) UI and output, and a zero-key demo mode that still runs the real pipeline code.

### What we learned

- For high-stakes extraction, the prompt is only half the system: normalisation, cross-checks and a second pass catch what a longer prompt cannot.
- Keeping the server stateless and the desk in the browser made privacy and hosting simple.
- Nemotron 3.5 Super VL handles Thai documents (Thai script, B.E. dates, mixed Thai/English layouts) well enough to be the single vision model for extraction and verification.

### What's next

- More document types (TM.30, work permits, parcel/customs notices) and multi-page "case files" (e.g. an extension packet checked against its checklist).
- Thai-language output for Thai family members.
- Optional email/calendar push and a page for families sharing one desk.
- A small evaluation set of real (redacted) documents to measure date accuracy per document type.

---

## Which Nebius products we used and how

- **Nebius Token Factory** — the inference API for all model calls (`POST /v1/chat/completions`), called **directly** with a Bearer API key. Model: `nvidia/Nemotron-3.5-Super-VL` (image2text, 121B params, 1M context, $0.30/$0.90 per 1M tokens), region us-north1. Three calls per analysis: extraction (image → JSON), verification (image + JSON → corrections), rule-note synthesis (text). Token usage from each response is priced with the catalog rates and shown in the UI.
- **Nebius AI Cloud** — not required for this workload (no self-hosted GPU work).

## Partner technologies and where they are used

- **NVIDIA Nemotron 3.5 Super VL `nvidia/Nemotron-3.5-Super-VL`, hosted on Nebius Token Factory** — the core model for every extraction and the verification pass; it reads the Thai script, transcribes, and fills the JSON schema with dates in both the printed Buddhist Era and Gregorian forms.
- **Tavily Search API** — `POST https://api.tavily.com/search` (`search_depth=basic`, `max_results=4`, `include_domains` per document type; endpoints: Search only). Used at runtime for every known document type to ground the "Rule check" notes; notes are kept only if their `source_url` appears in Tavily's results.

---

## How to test it (for judges)

**Option 0 — click it online (no install, no keys)**

Open <https://gvspete-hue.github.io/khaojai/> and press a sample chip (ตม.47 90-day receipt / MEA Electricity bill / SHIS School invoice). This offline preview loads precomputed analyses produced by the same pipeline; it is labelled "Offline preview".

**Option A — no keys (demo mode, 1 minute)**

```bash
cd khaojai
pip install -r requirements.txt
uvicorn app.main:app --port 8000
# open http://127.0.0.1:8000/ and click a sample chip: "ตม.47 90-day receipt", "MEA Electricity bill", "SHIS School invoice"
```

The three sample documents return canned model outputs through the real pipeline: B.E.→C.E. conversion, a corrected B.E. year on the MEA bill, verification corrections on the school invoice, `.ics` download, and the desk.

**Option B — live with Nebius Token Factory (your own key)**

```bash
export NEBIUS_API_KEY=<your Token Factory API key>
export TAVILY_API_KEY=<optional Tavily key for the cited rule check>
uvicorn app.main:app --port 8000
```

Upload `samples/sample_90day_receipt.png` or any photo of a printed Thai/English document (JPEG/PNG/WebP ≤ 8 MB). Try the Korean toggle (한국어).

**Tests**

```bash
pip install -r requirements-dev.txt
python -m pytest      # 78 passed
```

No login is needed anywhere; the only credentials are the API keys you set yourself.

---

## Feedback questions (draft answers)

- *How was your experience with Nebius Token Factory?* — Straightforward: an OpenAI-compatible endpoint, clear model catalog with per-model pricing, and vision input as a base64 data URL worked on the first try. The model card naming the model for document understanding and agents (`Nemotron 3.5 Super VL`) matched our use case.
- *What could be improved?* — A native structured-output parameter (JSON schema) per model would reduce prompt-side schema repetition; we handled the `response_format` downgrade path defensively.
- *How was your experience with the NVIDIA model?* — Strong on Thai script and mixed Thai/English forms; its Gregorian conversions were usually right, and when they were not, our deterministic engine caught them — which is exactly the division of labour we designed for.
- *Tavily?* — Simple `POST /search` with domain inclusion; allowed us to constrain rule lookups to government domains and to filter citations against returned URLs.
