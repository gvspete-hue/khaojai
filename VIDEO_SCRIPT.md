# KhaoJai — demo video script (≤ 3:00, target 2:45)

Nebius AI Builder Hackathon requires a public YouTube video, **under 3 minutes**, with audio that explains how the project uses Nebius AI Cloud and/or Nebius Token Factory. Record the screen (QuickTime / OBS) with your voice. Show the app **actually working** — no AI-generated footage.

**Before recording**

```bash
cd projects/khaojai
export NEBIUS_API_KEY=...      # Token Factory key
export TAVILY_API_KEY=...      # optional, so the rule check is live
uvicorn app.main:app --port 8000
# browse: http://127.0.0.1:8000/   (Chrome, 100% zoom, closed bookmarks bar, language EN → then KO)
```

Keep these windows/tabs ready: the app at `/web/`, `docs/RULES_RESEARCH.md` (not needed on screen), and a terminal showing the request log (optional: `uvicorn` access log shows `POST /api/analyze 200`).

---

## 0:00 – 0:12 · The hook

**Screen**: the KhaoJai landing page.
**Voice**: "This is a Thai 90-day immigration receipt. Next to it is a Thai electricity bill that has a Buddhist-Era date printed as 2570. If an AI reads the first one wrong by a year — that's between you and Immigration. This is KhaoJai: it reads Thai paperwork with Nemotron 3.5 Super VL on Nebius Token Factory, then writes a plan — with the dates checked by code."

## 0:12 – 0:40 · The problem, in one photo

**Screen**: click the sample chip **"ตม.47 90-day receipt"**. Point to the preview, then the result card.
**Voice**: "I live in Bangkok. Paperwork like this is in Thai, dated in the Buddhist Era, and always has a deadline. Upload it — the photo goes straight to `nvidia/Nemotron-3.5-Super-VL` through the Nebius Token Factory API at `api.tokenfactory.nebius.com`. No third-party router. It comes back as strict JSON: the document type, a verbatim transcription, the fields, every date printed on the page, and what the owner has to do."

## 0:40 – 1:05 · Code owns the calendar

**Screen**: point to the **Dates on the document** table: "15 ตุลาคม 2569 → 15 Oct 2026 · พ.ศ. 2569 → C.E." and "13 มกราคม 2570 → 13 Jan 2027"; then the **D-15** deadline box and the action chip "13 Jan 2027 · in 15 days".
**Voice**: "Here's the part a chat model cannot be trusted with. Thai official dates are Buddhist Era: 2569 is 2026 — and the year rolls over to 2570 in January. The model's conversion is only a claim. A deterministic Thai calendar engine re-parses every printed date — Thai digits, Thai month names, two-digit years, the year rollover — converts it, and overrules the model when they disagree. The deadline countdown, the urgency, and the `.ics` reminder are all computed from that verified date, against today in Bangkok."

## 1:05 – 1:30 · When the model slips, the system catches it

**Screen**: click **"MEA Electricity bill"**. Scroll to the dates table: the issue date shows **"corrected (was 2569-12-29)"**. Then click **"SHIS School invoice"** (Verification pass: "Second reading corrected the first", `fields.total_raw 104,000.00 → 104,500.00 THB`).
**Voice**: "Two mistakes are built into the demo on purpose, because this is what actually happens. On the bill, the first pass left a date in the Buddhist Era — the calendar engine caught it and corrected it. On the school invoice, the first pass misread the total. A second call to the same model — the verification pass — re-reads the same photo, returns corrections as JSON paths, and the code applies them. You can see exactly what changed. The cost meter at the bottom shows three model calls — a fraction of a cent."

## 1:30 – 1:55 · Live rules with real sources

**Screen**: scroll to **Rule check** (with `TAVILY_API_KEY` set: "Checked live with Tavily · 4 sources", notes with links). Click a source link to show the authority page.
**Voice**: "For known document types, KhaoJai asks Tavily — restricted to the issuing authority's domain, immigration.go.th or mea.or.th — and Nemotron writes short notes from the snippets. A note is only kept if its source URL is one Tavily actually returned. Then one click turns the deadlines into calendar reminders — and the document goes to my desk, which lives in this browser, not on a server."

## 1:55 – 2:15 · Korean, and the desk

**Screen**: toggle **한국어**; click the school invoice sample; show the Korean result; add to desk; show the desk with two documents sorted by deadline; click **".ics 알림 받기"** so the file downloads.
**Voice**: "The whole thing works in Korean too — same prompts, same deterministic engine, same sources — because the people who need this are families like mine. The desk sorts saved documents by the next deadline."

## 2:15 – 2:35 · Architecture in one breath

**Screen**: scroll to **How KhaoJai works** (three cards) or a simple diagram slide.
**Voice**: "The architecture is deliberately boring where it matters: a stateless FastAPI server; three calls per analysis to `nvidia/Nemotron-3.5-Super-VL` on Nebius Token Factory — extraction, verification, rule notes; deterministic Python owns date conversion, deadlines and the `.ics`; Tavily supplies the live sources. No database, no image storage — the desk is localStorage."

## 2:35 – 2:45 · Close

**Screen**: back to the landing page, or the GitHub repo with the MIT license in the About section.
**Voice**: "KhaoJai is MIT-licensed, has 78 tests, and runs with no keys in demo mode. With a Nebius key, it reads your own Thai paperwork. Thai paperwork, read and sorted. Thank you."

---

## Publishing checklist
- [ ] Length ≤ 3:00 (aim 2:45), audio explains Nebius Token Factory usage explicitly
- [ ] Upload to YouTube as **Public**, title "KhaoJai — Thai paperwork, read and sorted (Nebius AI Builder Hackathon)"
- [ ] Paste the URL into `README.md` and the Devpost submission
- [ ] No third-party trademarks or copyrighted music
