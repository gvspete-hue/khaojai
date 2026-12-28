# KhaoJai (เข้าใจ) — Thai paperwork, read and sorted

**Entry for the [Nebius AI Builder Hackathon](https://nebiusaibuilderhackathon.devpost.com/)** (Devpost / Nebius, closes 2027-03-11 12:00 PST, $50,000 prize pool).

KhaoJai turns a photo of Thai paperwork into an action plan: what the document is, what you must do, and **by when** — with the deadline already on your calendar.

- **Repository**: <https://github.com/gvspete-hue/khaojai> (MIT)
- **Live preview (no keys, offline demo)**: <https://gvspete-hue.github.io/khaojai/> — click a sample chip; precomputed analyses load through the same UI. The FastAPI app below is the full, live version.

- **Vision**: `nvidia/Nemotron-3.5-Super-VL` on **Nebius Token Factory** (called directly, no third-party router)
- **Deterministic half**: a Thai calendar engine converts Buddhist-Era dates (พ.ศ. / B.E.) to the Gregorian calendar and overrules the model when they disagree
- **Verification**: the same photo is read a second time; corrections are applied by JSON path
- **Live rules**: **Tavily Search** restricted to the issuing authority's domain (immigration.go.th, mea.or.th, …) → short notes citing only retrieved pages
- **Output**: plain-language summary (English / 한국어), action checklist, dates table, `.ics` calendar reminders, and a browser-local "desk" of saved documents

![KhaoJai landing](screenshots/01-landing.png)
![Result card — 90-day receipt](screenshots/02-result-90day-en.png)

| Result — MEA bill (B.E. date corrected) | Result — Korean, school invoice (verification corrections) |
|---|---|
| ![MEA bill](screenshots/04-result-mea-correction-en.png) | ![School invoice KO](screenshots/05-result-school-ko.png) |

---

## Why it matters

Thailand's official paperwork — Immigration Bureau receipts (TM.47, TM.30, extensions), MEA/PEA bills, international-school invoices, bank letters — is printed in Thai, dated in the Buddhist Era, and full of deadlines that carry real consequences (fines, disconnection, lost seats). There are millions of long-stay foreign residents, families, retirees and missionaries navigating this every day. A general-purpose OCR or chat assistant will usually summarize the page, but a date one year off — or one B.E. year that never got converted — is exactly the failure a person cannot afford.

So KhaoJai splits the job in two:

1. **The model reads the page** — transcription, document type, fields, dates, amounts, actions in strict JSON.
2. **Code owns the arithmetic and the checking** — Thai digits, Thai/English month names, B.E. → C.E. conversion (including the year rollover from B.E. 2569 = 2026 into B.E. 2570 = 2027), deadline countdown, urgency buckets, and the cross-check of the model's own claimed dates. A second model pass on the same photo looks for misreads; the first slip we caught in development was an unconverted B.E. year on a bill and a total misread on a school invoice — both repaired automatically.

Known document types additionally get a **live rule check**: Tavily is queried within the authority's domain and Nemotron writes up to three short notes, each tied to a URL that was actually returned.

## Screenshots

| | |
|---|---|
| ![Desk](screenshots/06-desk-ko.png) | ![Mobile](screenshots/09-mobile-result.png) |

More: [`screenshots/`](screenshots/) — full-page, English, Korean, mobile, and the desk.

---

## Quickstart

Requirements: Python 3.11+ (built and tested on 3.12).

```bash
cd projects/khaojai
pip install -r requirements.txt
cp .env.example .env        # optional for demo mode
uvicorn app.main:app --port 8000
# open http://127.0.0.1:8000/  (redirects to /web/)
```

Want a look first? The GitHub Pages copy at <https://gvspete-hue.github.io/khaojai/> serves the same UI in offline preview mode with precomputed sample results (no backend, no keys).

### Two modes

| Mode | When | What happens |
|---|---|---|
| **Demo (mock)** | default when `NEBIUS_API_KEY` is unset | The three bundled sample documents return canned analyses produced by the same pipeline (dates, verification, deadlines and `.ics` all real). Clearly labelled "Demo mode". |
| **Live** | `NEBIUS_API_KEY` set (and optionally `TAVILY_API_KEY`) | Each upload calls Nebius Token Factory directly. |

```bash
# live
export NEBIUS_API_KEY=...        # https://tokenfactory.nebius.com  → API keys
export TAVILY_API_KEY=...        # optional — enables the cited rule check
uvicorn app.main:app --port 8000
```

Other settings (all optional, see `.env.example`): `KHAOJAI_VISION_MODEL` (default `nvidia/Nemotron-3.5-Super-VL`), `KHAOJAI_TEXT_MODEL`, `KHAOJAI_VERIFY=1`, `KHAOJAI_RULES=1`, `KHAOJAI_MAX_UPLOAD_BYTES`, `KHAOJAI_RATE_LIMIT_PER_HOUR` (default 40).

### Tests

```bash
pip install -r requirements-dev.txt
python -m pytest          # 78 tests
```

Coverage: Thai date parsing (24 formats + rejections, year rollover, digits, month abbreviations, UTC+7 "today"), .ics builder and line folding, Nebius client (request shape, auth header, retries, 401, `response_format` fallback), Tavily client, the full pipeline on mock and live paths with fakes (repair pass, verification failure, citation filtering, overdue risk), and the HTTP API (413/415/429, Korean, ICS, static files).

### The bundled sample documents

`samples/` holds three **synthetic** documents rendered as realistic photos (watermarked *SAMPLE — NOT A REAL DOCUMENT*):

| File | Document | What it demonstrates |
|---|---|---|
| `sample_90day_receipt.png` | Immigration Bureau TM.47 90-day receipt (filed 15 Oct 2569, next due 13 Jan 2570) | B.E. → C.E. across the year rollover; 15-day window |
| `sample_mea_bill.png` | MEA electricity bill (due 12 Jan 2570, 1,284.50 THB) | deterministic correction of an unconverted B.E. year |
| `sample_school_invoice.png` | International school invoice, student ARA JO (total 104,500.00 THB, due 8 Jan 2570) | verification pass corrects a misread total |

Regenerate them with `python scripts/make_samples.py` (Playwright Chromium, so Thai is shaped properly) and rebuild the offline demo JSON with `python scripts/build_demo.py`.

---

## How it uses Nebius (and partners)

Every live analysis makes three Token Factory chat-completion calls to **`nvidia/Nemotron-3.5-Super-VL`** (price $0.30 / 1M input, $0.90 / 1M output per the Token Factory catalog):

| # | Call | Input | Output |
|---|---|---|---|
| 1 | **Extraction** | system prompt + user text (today in Bangkok, optional note) + photo as base64 data URL | strict JSON: `doc_type`, `transcription`, `fields`, `dates[]` with raw + CE, `money[]`, `key_points`, `what_to_do[]`, `summary`, `uncertainty`, `risk_level` |
| 2 | **Verification** | same photo + the first-pass JSON | `{agree, confidence, corrections[{path, extracted, correct, reason}], missing, notes}` — corrections are applied by dotted JSON path, then normalisation runs again |
| 3 | **Rule notes** | document facts + Tavily snippets | `{notes[{note, source_url}]}` — a note whose URL is not in the retrieved set is dropped |

If call 1 returns malformed JSON, a repair call rewrites it into valid JSON before failing; if the `response_format` parameter is rejected by the model, the client retries once without it. Every call's token usage is summed into a cost meter shown in the UI ("3 model calls · est. $0.00xx USD").

**Nebius products used:** Nebius Token Factory (runtime inference API, called directly at `https://api.tokenfactory.nebius.com/v1/chat/completions`). No third-party router. Nebius AI Cloud is not needed for this workload.

**Partner technologies (optional tracks):**
- **NVIDIA Nemotron 3.5 Super VL** — the core vision-language model: every extraction and verification runs on it (eligibility for *Best Use of NVIDIA*).
- **Tavily Search** — runtime search for the rule check (`POST /search`, authority domains, `basic` depth, ≤4 results) (eligibility for *Best Use of Tavily*).

---

## API

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | 307 → `/web/` (the desk UI) |
| `/web/` | GET | Static single-page app (`index.html`, `styles.css`, `app.js`, `fonts/`, `demo/`) |
| `/api/health` | GET | Mode (live/mock), model ids, whether Tavily/verify/rules are on — no secrets |
| `/api/analyze` | POST | `multipart/form-data`: `file` (JPEG/PNG/WebP ≤ limit), `language` (`en`\|`ko`), optional `note`, `verify`, `rules` → `AnalyzeResult` JSON |
| `/api/ics` | POST | `{events:[{date, summary, description, uid}]}` → `text/calendar` `.ics` download |
| `/samples/<file>` | GET | The three sample document images |
| `/docs` | GET | OpenAPI (FastAPI) |

The server is **stateless**: an uploaded image is sent to Token Factory for the request and never written to disk. The "desk" (saved results) lives in the browser's `localStorage`. Per-IP sliding-window rate limit (`KHAOJAI_RATE_LIMIT_PER_HOUR`, default 40/h) and a concurrency cap of 4 protect the credits.

## Project layout

```
projects/khaojai/
├── app/
│   ├── main.py            FastAPI app, routes, rate limiter, static mounts
│   ├── config.py          env-based Settings (live vs mock, models, limits)
│   ├── pipeline.py        extract → normalise → verify → rules → deadlines
│   ├── thai_dates.py      Thai calendar engine (B.E./C.E., Thai digits/months, urgency)
│   ├── prompts.py         extraction / verification / rule-notes / repair prompts
│   ├── nebius_client.py   Token Factory client (httpx, retries, JSON parsing, cost)
│   ├── tavily_client.py   Tavily Search client
│   ├── rules.py           document-type catalogue, static guidance, search plans
│   ├── ics.py             RFC 5545 .ics builder (folding, escaping, VALARM)
│   ├── models.py          pydantic response models
│   ├── mock_provider.py   offline fixtures keyed by sample image hash
│   └── mock_fixtures.py   canned EN/KO model outputs for the samples
├── web/                   index.html, styles.css, app.js, fonts/NotoSansThai.ttf, demo/*.json
├── samples/               three synthetic sample documents (PNG)
├── scripts/               make_samples.py · build_demo.py · take_screenshots.py · demo_cli.py
├── tests/                 pytest suite (78 tests)
├── screenshots/           UI captures
├── docs/RULES_RESEARCH.md hackathon rules, eligibility and credit steps (checked 2026-12-29)
├── ARCHITECTURE.md · SUBMISSION.md · VIDEO_SCRIPT.md · LICENSE (MIT)
```

## Limitations & honest notes

- KhaoJai is a **reading aid, not legal advice**. Dates and fees must be confirmed with the issuing office; the UI says so in the footer.
- The model can misread poor photos; the verification pass and the "Check these by eye" list surface uncertainty, but a blurry document can still be wrong.
- The static guidance in `rules.py` is evergreen and hedged; only the Tavily-checked notes are live. If `TAVILY_API_KEY` is missing, the rule check is marked as not run.
- Only the bundled samples work in demo mode; any real image needs `NEBIUS_API_KEY`.
- Thai handwriting is not supported; the pipeline is tuned for printed receipts, bills and forms (Thai, English or mixed).
- The sample documents are fictional (names, passport and account numbers are invented).

## Hackathon checklist (Nebius AI Builder Hackathon)

Done in this repository:
- [x] Working project that calls Nebius Token Factory directly (`nvidia/Nemotron-3.5-Super-VL`)
- [x] Public repo with MIT `LICENSE` at root, README with setup and run instructions
- [x] Hosted offline preview on GitHub Pages (<https://gvspete-hue.github.io/khaojai/>)
- [x] Sample inputs + screenshots + evaluation-ready mock mode (no keys needed to see it work)
- [x] Video script (`VIDEO_SCRIPT.md`) and Devpost copy (`SUBMISSION.md`)
- [x] Rules & eligibility research (`docs/RULES_RESEARCH.md`)

Still needs 조융 님:
- [ ] Sign up for the **Nebius Builder Program** (`https://dev.nebius.com/builders`, free, up to 2 business days) and create a **Token Factory API key** (`https://tokenfactory.nebius.com`) — $25 Token Factory + $25 AI Cloud + $25 Tavily credits
- [ ] Optional: sign up for Tavily (`https://app.tavily.com`) and redeem the $25 credit
- [ ] Record and upload the ≤3-minute YouTube demo following `VIDEO_SCRIPT.md`
- [ ] Create the Devpost submission, paste from `SUBMISSION.md`, select partner tools **NVIDIA** and **Tavily**, answer the feedback questions (deadline 2027-03-11 12:00 PST)
- [ ] Optional: host the FastAPI app live with the Nebius key (any container host) for a clickable live URL; local run instructions and the offline Pages preview already satisfy the rules

## License

MIT — see [LICENSE](LICENSE). Noto Sans Thai (OFL 1.1) is bundled under `web/fonts/` — see `web/fonts/THIRD_PARTY_NOTICES.md`.
