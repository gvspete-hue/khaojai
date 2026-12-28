# KhaoJai — Architecture

```
                   ┌──────────────────────────── browser (web/) ────────────────────────────┐
                   │  upload / sample  ──►  POST /api/analyze (multipart)                  │
                   │  result card  ◄── AnalyzeResult JSON                                   │
                   │  desk (localStorage) · checks (localStorage) · .ics download           │
                   └───────────────────────────────────┬────────────────────────────────────┘
                                                       │
                                            ┌──────────▼──────────┐
                                            │  FastAPI (app/main) │  rate limit · concurrency 4
                                            └──────────┬──────────┘
                                                       │
                                          ┌────────────▼─────────────┐
                                          │   Pipeline (pipeline.py) │
                                          └────────────┬─────────────┘
        ┌──────────────────────┬──────────────────────┼───────────────────────┬──────────────────┐
        │ 1. Extraction        │ 2. Normalise         │ 3. Verification       │ 4. Rule check    │ 5. Deadlines
        ▼                      ▼                      ▼                       ▼                  ▼
 Nebius Token Factory   thai_dates.py          Nebius Token Factory    Tavily /search       next_due, days_left,
 nvidia/Nemotron-3.5-   B.E.→C.E., Thai digits  same photo + JSON       (domains restricted) risk bucket, .ics
 Super-VL  (image+text) → strict JSON          → corrections by path    ↓ snippets
                                                → re-normalise          Nebius (text) → cited notes
```

## Components

| Module | Responsibility |
|---|---|
| `app/main.py` | FastAPI factory `create_app(settings, pipeline)`, lifespan-managed pipeline, `RateLimiter` (sliding 1-hour window per client), semaphore, `/api/analyze` multipart validation (size → 413, magic-byte sniff → 415), `/api/ics`, `/api/health`, static mounts `/web`, `/samples`, `/demo`, `/` → `/web/` |
| `app/config.py` | Immutable `Settings` from env. `KHAOJAI_PROVIDER=auto` → `nebius` if `NEBIUS_API_KEY` else `mock` |
| `app/pipeline.py` | Orchestrates the five stages; deterministic normalisation; correction application (`_set_by_path`); total cross-check; deadline engine; builds `AnalyzeResult` |
| `app/thai_dates.py` | Pure functions: `parse_thai_date` (ISO, word-month DMY/MDY, numeric DMY, Thai digits ๐–๙, full/abbreviated Thai and English months, B.E. 24xx/25xx and 2-digit years), `days_until`, `urgency_for`, `today_bangkok` (fixed UTC+7) |
| `app/prompts.py` | Extraction, verification, repair and rule-note prompts with a strict JSON schema; output language `en`/`ko` |
| `app/nebius_client.py` | Async `httpx` client for Token Factory `/chat/completions`. Retries 408/409/425/429/5xx/timeouts (exponential backoff), one-off `response_format` downgrade on HTTP 400, no retry on 401/403. `parse_json_object` tolerates fences/prose. `estimate_cost_usd` from `MODEL_PRICES` |
| `app/tavily_client.py` | `POST /search` with Bearer auth; normalises `results[]` to `{title, url, content}` (drops entries without a URL) |
| `app/rules.py` | 17 document types with EN/KO labels; per-type Tavily query + authority domains; short hedged static guidance in EN/KO |
| `app/ics.py` | RFC 5545 builder: all-day VEVENTs, `VALARM` −2 days, escaping (`\\ \; \, \n`), 75-octet UTF-8-safe line folding, stable UID |
| `app/models.py` | Pydantic v2 response models (`AnalyzeResult`, `ActionItem`, `DateRef`, `Verification`, `RuleCheck`, `Usage` …) |
| `app/mock_provider.py` + `mock_fixtures.py` | Offline provider: maps the SHA-256 of uploaded bytes to one of three canned sample fixtures (EN/KO), so the same pipeline and UI run with no keys |
| `web/` | Single-page vanilla JS app: i18n EN/KO, drag & drop + client-side preview, staged loading messages, result card renderer (DOM built with `textContent`, never `innerHTML` from model output), localStorage desk with due-date sorting, client-side `.ics` fallback, offline preview via `web/demo/*.json` |

## Request flow (`POST /api/analyze`)

1. **Validate** — size ≤ `KHAOJAI_MAX_UPLOAD_BYTES` (default 8 MB), magic-byte sniff (JPEG/PNG/WebP); the client's Content-Type is not trusted.
2. **Extract** — one vision call to `nvidia/Nemotron-3.5-Super-VL` with system prompt + Bangkok today + optional user note + image data URL, `response_format={"type":"json_object"}`, `temperature 0.1`, `max_tokens 4096`. Malformed JSON → one repair call (`temperature 0`).
3. **Verify** (unless `KHAOJAI_VERIFY=0`) — a second vision call with the same photo and the first-pass JSON, asking only for `agree`, `confidence`, `corrections[]` (dotted path), `missing[]`, `notes[]`. Each correction is applied with `_set_by_path` and logged with `applied: true/false`. A failed verification call does not fail the analysis — it is reported in `uncertainty`.
4. **Normalise** (`_normalize`, deterministic, language-aware messages):
   - `doc_type` whitelist; `confidence` clamped; key points truncated.
   - **Dates**: every `dates[].raw` is re-parsed by `parse_thai_date`. The engine's value is final. If the model's claimed `ce` is not a plausible Gregorian date or differs → `corrected: true`, `original_ce_claim` kept, an `Uncertainty` note added. B.E. years become `is_be: true`, `be_year`.
   - **Actions**: `due_date_ce` re-parsed (ISO or Thai); invalid → `null` + uncertainty; `days_left` and `urgency` computed against today (Bangkok).
   - **Money**: `amount_thb` numeric or parsed from `raw`. If `fields.total_raw` parses to a number and a "Total…" line disagrees, the parsed total wins and an uncertainty note records the mismatch; a stale `raw` string is synced to `total_raw`.
   - **Fields**: date fields are parse-checked; long strings capped.
5. **Rule check** — for types with a guide: Tavily `search(query, include_domains=domains, max_results=4, search_depth="basic")`; then a text-only Nemotron call writes ≤3 notes; notes whose `source_url` is not in the retrieved URLs are dropped. Without a Tavily key or for unknown types → `status: skipped_*` with curated static guidance only. Tavily errors → `status: error`, static guidance still shown.
6. **Deadlines & risk** — `next_due` = earliest of action due dates and date entries whose meaning is `due`/`valid_until`; `next_due_days = next_due − today`; `risk_level = max(model risk, deterministic bucket)` with buckets ≤3 days = urgent, ≤14 = action_soon, else info; `risk_reason` localised.
7. **Result** — `AnalyzeResult` (language, provider, models, usage, estimated cost, warnings, `image_sha256`). The image itself is not stored anywhere.

## Design decisions

- **Model reads, code decides.** LLMs are good at reading Thai pages and bad at calendar arithmetic under shift (B.E. offset, two-digit years, rollover). Dates are therefore converted and compared in pure Python; the model's conversion is treated as a claim, not a fact. This is visible in the UI ("corrected (was 2569-12-29)").
- **A verification pass with a correction path.** The verifier's output is machine-applicable (`fields.total_raw`, `money.2.amount_thb`) and every correction is logged with `applied`, so the reader sees exactly what changed.
- **Citations are checked, not trusted.** Rule notes only survive if their `source_url` equals a URL Tavily returned, and searches are domain-restricted per document type.
- **Stateless server.** Nothing on disk: uploads flow through memory to Token Factory; the desk is browser-side. Simple to host, easy to reason about privacy.
- **Cost meter.** Token usage from each response is priced with the catalog rates and returned to the UI, so a user on the $25 credit knows an analysis costs a fraction of a cent.
- **Demo mode that exercises the real code.** Mock mode only swaps model outputs; normalisation, verification-correction application, deadline logic, `.ics` and the API are the same code paths covered by tests.
- **Bilingual by design.** Korean (the owner's language) and English share the same prompts, static guidance and UI strings; Thai proper nouns and transcriptions stay in Thai.

## Failure handling

| Failure | Behaviour |
|---|---|
| Nebius 401/403 | HTTP 502 with "NEBIUS_API_KEY" hint; no retry |
| Nebius 429/5xx/timeout | 2 retries with backoff, then 502 |
| Extraction not JSON | one repair call, then 502 |
| Verification fails | analysis continues, `verification.ran=false`, uncertainty note |
| Tavily fails / no key | `rule_check.status = error / skipped_no_key`, static guidance shown |
| Unparseable date | `ce: null`, visual warning, uncertainty note |
| Image too large / wrong type | 413 / 415 with a localised UI message |
| Rate limit | 429 (default 40 analyses per hour per client) |
