# Hackathon rules research — Nebius AI Builder Hackathon & PICO Space Program

Checked **2026-12-29 (KST)** against the official Devpost pages and rules.

| | Nebius AI Builder Hackathon | Build with AI – PICO Space Program |
|---|---|---|
| Devpost | `nebiusaibuilderhackathon.devpost.com` | `pico-space-program.devpost.com` |
| Sponsor | Nebius B.V. (admin: Devpost) | XR Bootcamp GmbH (PICO brand partner) |
| Prize pool | **$50,000** in cash + partner credits | **$66,000** in cash (48 prizes) |
| Submission deadline | **2027-03-11 12:00 PST** (2027-03-12 05:00 KST) | **2027-02-01 12:00 PST** (2027-02-02 05:00 KST) |
| Judging | 2027-03-12 → 2027-04-09 | 2027-02-01 → 2027-02-15 |
| Winners | around 2027-04-27 12:00 PST | around 2027-02-25 14:00 PST |
| **Eligibility (individual)** | **South Korea and Thailand are both on the Eligible Countries list** (§3) | US, Canada (excl. Quebec), EU/EEA, UK, Switzerland, Türkiye, Albania, Andorra, Armenia, Bosnia and Herzegovina, Georgia, Kosovo, Moldova, Monaco, Montenegro, North Macedonia, San Marino, Serbia, Ukraine — **Korea and Thailand are not eligible** |
| Solo entry | Yes | Only for eligible individuals. A non-eligible person may be a *Non-Eligible Team Member*: the team's Representative must be eligible, and **prizes go to eligible members only** (§3) |
| Entry limit | Multiple submissions allowed if substantially different | Up to 5 projects per entrant |

**Decision (2026-12-29):** build for the **Nebius AI Builder Hackathon**. PICO cannot pay prize money to a Korea/Thailand resident entering solo; Nebius explicitly lists both Korea and Thailand and accepts solo entries.

---

## 1. Nebius AI Builder Hackathon — official requirements

Source: `https://nebiusaibuilderhackathon.devpost.com/` and `/rules` (last checked 2026-12-29).

### What to build
- Build or update an AI-powered software application that uses **at least one** Nebius product:
  - **Nebius Token Factory** — the project must call the Token Factory inference API **directly at runtime**, not through a third-party router or provider; or
  - **Nebius AI Cloud** — cloud compute for the core AI workload must run on Nebius AI Cloud (VMs, GPU clusters, serverless).
- Other services may be used for integrations, data, tools and frontend hosting. Using both Nebius products is not required.

### What to submit
- Working project; hosted URL (web app, APK, TestFlight) **or**, for local projects (CLI, agent, library…), the public repository URL with clear install and run instructions.
- Text description: what, why, how, **which Nebius products and how**.
- **Demo video**: public YouTube, **≤ 3 minutes**, with audio explaining how the project uses Nebius AI Cloud and/or Token Factory.
- **Public code repository** (GitHub/GitLab/Bitbucket) with all source, assets and instructions, and an **OSI-approved license at the root** (e.g. MIT) visible in the About section.
- README with setup instructions.
- Feedback questions about Nebius products / partner tools.
- Select and identify any partner tools used.

### Judging criteria (equally weighted)
1. **Technological Implementation** — how well built, how effectively it uses Nebius AI Cloud and/or Token Factory.
2. **Presentation & Documentation** — video shows the project working end to end; easy to understand.
3. **Potential Impact** — credible, specific case for solving a real problem for a real audience, actually addressed.
4. **Quality of the Idea** — creative, non-obvious use of Nebius products; genuine understanding of the problem space.

### Prizes (Section 8)

| Prize | Value | Qty | Eligible submissions |
|---|---|---|---|
| Grand Prize | $20,000 | 1 | All eligible |
| Second Place | $15,000 | 1 | All eligible |
| Third Place | $10,000 | 1 | All eligible |
| Best Use of NVIDIA | **$5,000** | 1 | Projects that **meaningfully use NVIDIA Nemotron 3.5 Super VL** as part of the solution |
| Best Use of Tavily | **$5,000 in Tavily credits** (no cash value) | 1 | Projects that make a **functional, runtime call to the Tavily API** |
| Best Use of Composio | 1 year Composio Pro + $4,000 instant credits | 1 | Projects that make a functional, runtime call to Composio |

A project can win one overall prize and up to one bonus prize. Winners must complete affidavits; non-US winners may need W-8BEN; prizes paid by bank transfer. Winners responsible for taxes.

### Free credits — Nebius Builder Program
- Sign up free at **`https://dev.nebius.com/builders`** (approval up to 2 business days — sign up early).
- Included: **$25 Token Factory credits + $25 Nebius AI Cloud credits + $25 Tavily credits** (plus $50 Toloka credit, $1 NVIDIA × Nebius certification).
- Credits must be applied to the entrant's Nebius account **before the submission deadline (2027-03-11)**.
- Additional credits can be requested through the **Nebius Discord** (discretionary).
- **Needs 조융 님's own sign-in** (Google or GitHub) at Token Factory / Builder Program — an API key is issued from `https://tokenfactory.nebius.com` (sign in → API keys).
- Tavily credit: redeem at `https://app.tavily.com` after signing up for Tavily (required for Best Use of Tavily: team must have signed up for Tavily and used it in the project).

### NVIDIA Nemotron 3.5 Super VL on Token Factory (our primary model)
From the Token Factory model catalog (2026-12):
- model id: **`nvidia/Nemotron-3.5-Super-VL`**
- type: image2text; vendor nvidia; 121B parameters (120B total / 12B active); context window 1,024K tokens; region `us-north1`
- price: **$0.30 / 1M input tokens, $0.90 / 1M output tokens** (cached input $0.06)
- recommended for document understanding, web research and agents working with visual information
- API: OpenAI-compatible `POST https://api.tokenfactory.nebius.com/v1/chat/completions`; images as URL or `data:<mime>;base64,...`; `response_format: {"type":"json_object"}` supported
- Also available: `nvidia/Nemotron-3.5-Lightning` (text, $0.06 / $0.24), `nvidia/Nemotron-3-Ultra-550b-a55b`

Using this model through Token Factory satisfies the Nebius requirement **and** the "Best Use of NVIDIA" eligibility in one move.

### Tavily API (optional runtime call)
- `POST https://api.tavily.com/search`, header `Authorization: Bearer tvly-…`
- body: `query`, `search_depth` (`basic` = 1 credit), `max_results`, `include_domains`, `include_answer`
- response: `results[].{title, url, content}`

---

## 2. Build with AI – PICO Space Program — why we did not enter

Source: `https://pico-space-program.devpost.com/` and `/rules` (rules last updated 2026-12-22).

- Spatial app for the PICO Platform built with **PICO Spatial SDK (Kotlin/Android)** or **Unity (recommended; Godot etc. judged in the Unity track)**; runs on PICO hardware **or the official PICO emulator** ("No Headset Needed").
- Submit: installable APK download link, testing instructions, public YouTube demo **< 3 min**, submission form (inspiration, how built, AI tools used, track, categories). Public GitHub repo is required **only** for Headset Project Prizes.
- Prizes (48 total, $66,000): Native SDK Track 1st $10,000 / Runner-up $5,000 / 4 + 4 Honorable Mentions $1,000; Unity Track 1st $5,000 / Runner-up $2,000 / 4 + 4 Honorable Mentions $1,000; Best Use of Frontier Models $1,500 + $1,000; Best Use of Agentic Workflow $1,500 + $1,000; Best Mobile App Port $1,500 + $1,000; four Best XR Port categories ($1,500 / $1,000 ×2 / $1,000); University Cup 5 prizes ($1,000 → $300); Most Viral on Social 2 × $500.
- Judging: Innovation & Creativity 25%, Spatial Experience Design 25%, Technical Implementation 25%, Polish & Presentation 25%.
- **Eligibility blocker (§3):** individuals must be legal residents of the US, Canada (excl. Quebec), EU/EEA, UK, Switzerland, Türkiye, Albania, Andorra, Armenia, Bosnia and Herzegovina, Georgia, Kosovo, Moldova, Monaco, Montenegro, North Macedonia, San Marino, Serbia or Ukraine. A Korea/Thailand resident can only join as a **Non-Eligible Team Member** under an eligible Representative and **cannot receive a prize or finale travel**.
- Perks (Claude / Tripo / Visko AI credits, Mac Mini, travel stipends) are open to everyone except sanctioned regions, so the credits are not a reason to enter either.

---

## 3. Links
- Nebius hackathon: https://nebiusaibuilderhackathon.devpost.com/ · rules: https://nebiusaibuilderhackathon.devpost.com/rules · resources: https://nebiusaibuilderhackathon.devpost.com/resources
- Nebius Builder Program: https://dev.nebius.com/builders
- Token Factory quickstart: https://docs.tokenfactory.nebius.com/quickstart · model list: https://tokenfactory.nebius.com/model-catalog.md · vision: https://docs.tokenfactory.nebius.com/api-reference/examples/vision-capabilities
- Nemotron on Token Factory: https://nebius.com/services/token-factory/models/nvidia-nemotron-models-inference
- Tavily Search API: https://docs.tavily.com/documentation/api-reference/endpoint/search
- PICO Space Program: https://pico-space-program.devpost.com/ · rules: https://pico-space-program.devpost.com/rules
