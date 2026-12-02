<div align="center">

<img src="frontend/public/icon.svg" alt="VyapaarVaani logo" width="88" height="88">

# VyapaarVaani

**A voice-first credit (udhari), inventory and audit assistant for Indian kirana stores, built on the Wispr Flow Voice API.**

*Say it once. VyapaarVaani writes it, confirms it with the customer, tracks the stock and keeps a record nobody can quietly change.*

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.162-009688?logo=fastapi&logoColor=white)
![Vue](https://img.shields.io/badge/Vue-3.5-4FC08D?logo=vuedotjs&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-embedded-003B57?logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-one_command-2496ED?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/tests-102_passing-15803d)
![Languages](https://img.shields.io/badge/languages-11-1f2a5a)
![PWA](https://img.shields.io/badge/PWA-works_offline-f59e0b)

Wispr Flow Voice Hackathon · Track: Small Business

</div>

---

## Table of Contents

1. [Overview](#1-overview)
2. [Problem Statement](#2-problem-statement)
3. [Solution](#3-solution)
4. [Feature Summary](#4-feature-summary)
5. [User Interface](#5-user-interface)
6. [System Architecture](#6-system-architecture)
7. [Voice Entry Pipeline](#7-voice-entry-pipeline)
8. [Mitthu, the Voice Navigator](#8-mitthu-the-voice-navigator)
9. [Languages and Voice](#9-languages-and-voice)
10. [Offline-First Design](#10-offline-first-design)
11. [Data Model](#11-data-model)
12. [API Reference](#12-api-reference)
13. [Technology Stack](#13-technology-stack)
14. [Getting Started](#14-getting-started)
15. [Configuration](#15-configuration)
16. [Deployment](#16-deployment)
17. [Testing and Quality Assurance](#17-testing-and-quality-assurance)
18. [Security and Privacy](#18-security-and-privacy)
19. [Project Structure](#19-project-structure)
20. [Design Decisions](#20-design-decisions)
21. [Known Limitations and Roadmap](#21-known-limitations-and-roadmap)
22. [References](#22-references)

---

## 1. Overview

VyapaarVaani ("the voice of business") lets a shop owner keep books by speaking, in **Hinglish, Hindi, English or one of eight further Indian languages** (Marathi, Gujarati, Bengali, Punjabi, Tamil, Telugu, Kannada and Malayalam). The whole application, including the screens, the voice that reads entries back and the words it understands, follows the language the owner chooses. The owner says *"Sharma ji ka 500 udhari"*, *"50 Parle-G aaye"* or *"Ramesh ne 100 rupaye diye"*. The application:

1. transcribes the speech with the **Wispr Flow Voice API**, using the shop's own customer and item names as dictionary hints;
2. turns the transcript into a structured entry with a deterministic, rule-based Hinglish parser;
3. reads the entry back aloud and saves it **only after the owner confirms with "haan"**;
4. sends the customer a WhatsApp message with a confirmation link and a UPI payment link;
5. updates stock, outstanding dues and an append-only audit log in one database transaction.

A hands-free voice navigator, **Mitthu**, can be switched on when the owner's hands are full. It moves around the application and reads answers aloud, but it never records a business entry by itself.

The application is **offline-first**. Recordings made without connectivity are stored on the device and transcribed when the connection returns. Once installed, the app opens with no network at all.

## 2. Problem Statement

| Observation | Evidence |
|---|---|
| Most small shop owners do every task themselves: selling, restocking, accounts and credit. | Only about 12% of India's unincorporated non-farm establishments employ a hired worker (MoSPI QBUSE, Apr–Jun 2026) [1]. |
| Store credit is routine, but it is recorded from memory or in paper ledgers. Dues are forgotten, disputed or written off. | About 33% of surveyed kirana customers regularly buy on store credit (Flourish Ventures, 2022) [2]. |
| Bookkeeping apps ask the owner to stop, open a menu and type, exactly when hands and attention are busiest. | Text interfaces are error-prone for novice users, and voice plus graphical feedback works better for low-literacy users [4, 5]. |
| Typing in English is a barrier. | 57% of urban internet users prefer to use the internet in Indian languages (IAMAI–Kantar 2023) [3]. |
| Speech recognition is imperfect on Indian accents, so a voice tool must expect errors. | ASR benchmarks on Indian-accented English show clear room for improvement [7]. |
| Connectivity is unreliable at the busiest moments. | Operational constraint of the target users. |

These sources describe the context. The prototype was tested with 4 small business owners near Delhi Technological University, who preferred Hindi or Hinglish and trusted the read-back before saving; a longer pilot is still needed to measure outcomes.

## 3. Solution

VyapaarVaani is designed around one principle: **speech is the input, but nothing is recorded without explicit confirmation.** Every design choice assumes the transcript may be wrong:

- **Dictionary hints:** customer and item names are sent to Wispr Flow so uncommon names are spelled correctly.
- **Matching against known names:** the parser fuzzy-matches against the shop's own records, using phonetic keys and Devanagari transliteration.
- **Ask, don't guess:** missing or ambiguous details produce one short question ("Kitne rupaye?", "Ramesh ya Rakesh?").
- **Read-back before save:** every entry is spoken back and needs "haan" or a tap on a large green button.
- **Deterministic numbers:** all totals, ageing, trust scores and reorder quantities are computed by code from the ledger. No language model computes or invents figures.
- **Graceful degradation:** without a Wispr Flow key the browser's speech recogniser is used, and typing and example chips always work. Without connectivity, entries are queued.

## 4. Feature Summary

| Area | Capability |
|---|---|
| **Voice entries** | Credit, payments, sales and stock-in by voice or text; spoken read-back; confirmation before save; clarifying questions; unknown names offered as new customers. |
| **Spoken queries** | "Ramesh ka kitna baaki hai?", "kya khatam ho raha hai?", "kya mangwana hai?", "hisaab sunao", each answered from the database and spoken aloud. |
| **Credit management** | Dues ageing (oldest first); first-in-first-out settlement of payments; WhatsApp confirmation link for the customer; UPI payment link; one-tap reminder; printable statement. |
| **Credit caution** | An explainable 0–100 trust score per customer with its reasons, and a warning when a new credit entry would exceed the suggested limit. The owner decides. |
| **Inventory** | Automatic deduction on sale and item credit; low-stock and 7-day expiry flags; reorder suggestions based on recent sales velocity. |
| **Audit trail** | Append-only log of additions, cancellations, customer confirmations and offline entries. Entries are voided, never deleted, and a void reverses the stock effect. |
| **Mitthu navigator** | Off by default, wakes only on its name, navigates screens, reads summaries, answers questions; also usable through a typed command box. |
| **Offline operation** | Recordings queued in IndexedDB with the time they were spoken, transcribed on reconnect, read back with that time and saved with it; installable PWA that opens without a network. |
| **Languages** | Eleven languages selectable from the header and on first visit: on-screen text, speech recognition locale, Wispr Flow language hints, spoken replies in a voice chosen for the language, and the parser's vocabulary. Hindi replies are spoken from Devanagari text for correct pronunciation. |
| **Reporting** | Outstanding total, dues over 30 days, average days to collect, customer confirmation rate, UPI share, cancellations, top-selling items and change against a stored baseline. |
| **Deployment readiness** | Starts with no keys; `$PORT`-aware image; health check; proxy-aware HTTPS links; rate limiting; optional demo-reset mode. |

## 5. User Interface

The interface uses a "warm kirana" visual language: a cream ground, deep indigo ink and turmeric as the single accent colour. The accent is used at full strength only for the microphone and small data marks. Touch targets are at least 48 px and all user-facing text is short, Roman-script Hinglish. On desktop the voice panel stays in view beside the working screens. On a phone the same panel comes first and the screens are reached from a bottom tab bar.

### Desktop

| Ledger (Khata) | Read-back with credit caution |
|---|---|
| ![Khata screen: dues by age with a one-tap reminder for the oldest due](docs/screenshots/desktop-khata.jpg) | ![An entry read back with a credit caution and large Haan and Nahi buttons](docs/screenshots/desktop-readback.jpg) |
| **Stock and reorder** | **Report** |
| ![Stock screen: reorder suggestions and stock against minimum](docs/screenshots/desktop-stock.jpg) | ![Report screen: outstanding dues, change against baseline, collection metrics](docs/screenshots/desktop-report.jpg) |
| **Customer profile and trust score** | **Audit trail** |
| ![Customer screen: dues, trust score ring with reasons, reminder and statement](docs/screenshots/desktop-customer.jpg) | ![Audit screen: timeline of every change with actor](docs/screenshots/desktop-audit.jpg) |

### Languages

| First-run language chooser | Hindi (Devanagari throughout) |
|---|---|
| ![Language chooser with eleven languages, beta tags and voice availability](docs/screenshots/desktop-language-picker.jpg) | ![The application in Hindi, with a read-back and credit caution in Devanagari](docs/screenshots/desktop-hindi.jpg) |

| Chooser on a phone | Tamil (beta) | English report |
|---|---|---|
| ![Language chooser on a phone](docs/screenshots/phone-language-picker.jpg) | ![The application in Tamil answering a dues question](docs/screenshots/phone-tamil.jpg) | ![Report screen in English](docs/screenshots/phone-english-report.jpg) |

### Mobile

| Home | Read-back | Customer | Stock | Customer confirmation page |
|---|---|---|---|---|
| ![Phone home screen with microphone](docs/screenshots/phone-home.jpg) | ![Phone read-back](docs/screenshots/phone-readback.jpg) | ![Phone customer profile](docs/screenshots/phone-customer.jpg) | ![Phone stock screen](docs/screenshots/phone-stock.jpg) | ![Customer's own confirmation page opened from WhatsApp](docs/screenshots/phone-customer-confirm.jpg) |

## 6. System Architecture

```mermaid
flowchart TB
    subgraph Device["Owner's device (browser, installable PWA)"]
        direction TB
        UI["Vue 3 single-page app<br/>Khata · Stock · Audit · Report · Customer"]
        MIC["MicOrb<br/>MediaRecorder → 16 kHz WAV"]
        MIT["Mitthu<br/>VAD · wake-name match · intent rules"]
        Q[("IndexedDB<br/>offline voice queue")]
        SW["Service worker<br/>app-shell cache"]
        TTS["speechSynthesis<br/>hi-IN read-back"]
    end

    subgraph Server["FastAPI server (Docker container)"]
        direction TB
        API["REST API<br/>/api/*"]
        P["Rule-based Hinglish parser<br/>fuzzy + phonetic matching"]
        R["Reports and extras<br/>dues · FIFO · trust · reorder"]
        W["Wispr Flow client<br/>key stays on server"]
        CP["Customer pages<br/>/c/{token} · /statement/{id}"]
        DB[("SQLite<br/>customers · items · txns · audit")]
    end

    WF["Wispr Flow Voice API"]
    WA["WhatsApp deep link<br/>+ UPI deep link"]
    CUST["Customer's phone"]

    MIC -->|audio| API
    MIT -->|speech segments| API
    MIC -.->|no connectivity| Q
    Q -.->|replay on reconnect| API
    UI <--> API
    API --> W --> WF
    API --> P
    API --> R
    P --> DB
    R --> DB
    UI --> TTS
    API -->|confirm link| WA --> CUST
    CUST -->|taps Haan| CP --> DB
    SW -.->|serves shell offline| UI
```

| Component | Responsibility | Location |
|---|---|---|
| Vue single-page app | Screens, read-back card, KPI strip, offline snapshot of last data | `frontend/src/App.vue`, `views/`, `components/` |
| MicOrb | Tap-to-talk capture, live waveform, conversion to 16 kHz mono WAV, browser-recogniser fallback | `components/MicOrb.vue`, `audio.js` |
| Mitthu | Voice-activity detection, wake-name matching (including Devanagari), rule-based command intents | `assistant/vad.js`, `wake.js`, `intents.js`, `mitthu.js` |
| Offline queue | IndexedDB-backed queue and sequential replayer; transcripts cached so each recording is transcribed once | `offline.js`, `store.js` |
| Service worker | Network-first page, cache-first hashed assets; API and customer pages never cached | `frontend/public/sw.js` |
| REST API | Transcription proxy, parse, commit, void, state, reports, reminders, statements, customer confirmation | `app/main.py` |
| Parser | Tokenisation, Devanagari transliteration, Hindi number words, intent detection, fuzzy name matching | `app/parser.py` |
| Reports and extras | FIFO ledger, dues ageing, stock flags, baseline comparison, trust score, reorder, reminder text | `app/report.py`, `app/extras.py` |
| Storage | SQLite schema, demo seed, transactional writes, append-only audit log | `app/db.py` |

## 7. Voice Entry Pipeline

```mermaid
sequenceDiagram
    autonumber
    actor Owner
    participant App as Browser app
    participant API as FastAPI
    participant WF as Wispr Flow API
    participant DB as SQLite
    actor Customer

    Owner->>App: Taps mic, says "Sharma ji ka 500 udhari"
    App->>App: Record, resample to 16 kHz mono WAV
    App->>API: POST /api/transcribe (base64 WAV)
    API->>WF: Audio + dictionary hints (shop names, assistant name)
    WF-->>API: Transcript
    API-->>App: { text }
    App->>API: POST /api/parse { text }
    API->>DB: Read customers and items
    API-->>App: Draft + read-back (+ credit caution)
    App->>Owner: Speaks "Sharma ji, ₹500 udhari. Sahi hai?"
    Owner->>App: "Haan" (large green button)
    App->>API: POST /api/commit { draft_id }
    API->>DB: Insert entry, update stock, write audit (one transaction)
    API-->>App: WhatsApp link with confirm page and UPI link
    App->>Customer: Owner sends the WhatsApp message
    Customer->>API: Opens /c/{token}, taps "Haan, sahi hai"
    API->>DB: Mark customer-confirmed, write audit
```

**Understanding: cloud AI, then edge AI, then rules.** `app/nlu.py` tries three tiers and uses the first usable answer. Every tier is optional; with none configured the app behaves exactly as the rule-based version.

| Tier | Needs | When it is used |
|---|---|---|
| Cloud AI | Internet and a free `HF_TOKEN` (or any OpenAI-compatible key) | Best quality: free phrasing in any of the eleven languages, number words such as "dhai sau" (250) and "dedh kilo" (1.5) |
| Edge AI | Ollama on the shop's own machine (`docker compose --profile edge up`) | No internet, or the cloud tier is down or rate limited |
| Rules | Nothing | Always available, and the final fallback |

- **The model only reads; code decides.** Every value the model returns is checked against a fixed list (kind, query, unit, payment mode), names are matched to the shop's own customers and items with the same fuzzy matcher the rules use, and quantity × price is computed in code.
- **No invented numbers.** If the owner said digits, the model's amount and quantity must be numbers that are actually in the sentence (or quantity × price); otherwise the rules answer instead.
- **Nothing is saved without the owner's "haan".** AI drafts go through the same read-back and confirmation as before.
- **Privacy.** The cloud tier never receives the customer list, phone numbers, balances or history. Customer names in the sentence are replaced with "Customer A", "Customer B" before sending and mapped back on the server; digit runs that look like phone numbers are masked. Answers to questions are still computed from the local database. The edge tier runs on the shop's machine, so it may see the customer list.
- **Offline behaviour.** A tier that fails to connect is skipped for 60 seconds, so working without internet never waits on timeouts. Each reply carries `engine` (`cloud`, `edge` or `rules`), and the audit log records it.

**Rules parser.** `app/parser.py` is fully deterministic and needs no API key:
1. It tokenises the transcript and converts Devanagari digits.
2. It maps known Hindi words such as उधारी → *udhari*, and transliterates other Devanagari words, so शर्मा becomes *sharmaa*.
3. It reads Hindi number words, so "paanch sau pachaas" becomes 550.
4. It classifies the intent (credit, payment, sale, stock-in or query).
5. It matches one- and two-word chunks against the shop's customers and items, using both literal and phonetic similarity (*aaluu* ≈ *aloo*).
6. If two candidates score within 0.05 of each other, it asks the owner to choose instead of guessing.

## 8. Mitthu, the Voice Navigator

Wispr Flow is a speech-to-text service, not an on-device keyword detector. Mitthu therefore uses a browser voice-activity detector so that only speech segments are transcribed. It discards every transcript that is not addressed to it.

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> Listening: Owner taps Jagao
    Listening --> Thinking: Speech segment ends (700 ms quiet)
    Thinking --> Listening: Name absent, transcript discarded
    Thinking --> Awake: Name only
    Thinking --> Speaking: Name + command
    Awake --> Speaking: Command within 8 s
    Speaking --> Listening: Own voice ignored while speaking
    Listening --> Off: so jao, 10 min idle, screen hidden, no connectivity
```

| Command | Effect |
|---|---|
| "Mitthu, stock kholo" / "report kholo" / "audit kholo" | Opens the screen |
| "Mitthu, Ramesh ka khata kholo" | Opens the customer's profile |
| "Mitthu, hisaab sunao" | Reads the daily summary aloud |
| "Mitthu, Ramesh ka kitna baaki hai?" / "kya mangwana hai?" | Speaks the answer |
| "Mitthu, likho" | Treats the next sentence as an entry (read-back and "haan" still apply) |
| "Mitthu, haan" / "Mitthu, nahi" | Answers a pending read-back |
| "Mitthu, wapas" / "madad" / "so jao" | Back, help, sleep |

**Safety rules.**
- The microphone is closed until the owner switches Mitthu on, and the screen always shows the state.
- Transcripts not addressed to Mitthu are never stored or logged.
- The only voice command that changes a record is "haan" on a pending read-back.
- Mitthu mutes itself while speaking, so its own voice cannot wake it.
- Mitthu does not run offline, and its audio is never queued. The one exception is an explicit "likho" dictation.

## 9. Languages and Voice

The owner chooses a language on first visit or from the header chip, and the choice is remembered on the device. It controls five things at once:

| Layer | What changes |
|---|---|
| Screen | Every label, button, hint, empty state and example chip (`frontend/src/locales/*.js`) |
| Listening | The browser recogniser's locale (`hi-IN`, `ta-IN`, …) and the language hints sent to Wispr Flow |
| Understanding | The parser adds that language's words for credit, payment, sale, stock arrival, questions, numbers, units and currency (`app/parser.py`) |
| Replies | Read-backs, answers, clarifying questions, cautions, summaries, trust reasons and WhatsApp messages (`app/i18n.py`) |
| Voice | A voice is selected explicitly for the language (a Google voice first, then an on-device one). If the device has none, the chooser marks the language "no voice" and the app says so |

| Language | Code | Status |
|---|---|---|
| Hinglish (Roman letters) | `hinglish` | Complete; shown in Roman letters, **spoken from Hindi Devanagari text** |
| हिन्दी Hindi | `hi` | Complete |
| English | `en` | Complete |
| मराठी Marathi, ગુજરાતી Gujarati, বাংলা Bengali, ਪੰਜਾਬੀ Punjabi | `mr`, `gu`, `bn`, `pa` | Beta |
| தமிழ் Tamil, తెలుగు Telugu, ಕನ್ನಡ Kannada, മലയാളം Malayalam | `ta`, `te`, `kn`, `ml` | Beta |

**Correct Hindi pronunciation.** A Hindi voice reading Roman Hinglish ("Sahi hai?") sounds wrong, and Chrome otherwise falls back to an English voice. Every reply therefore carries two forms:
- `text`, shown on screen in the chosen language;
- `say`, spoken in the voice's language.

For Hinglish, `say` is rendered from the Hindi templates. Customer and item names are written in Devanagari, using the shop's Devanagari alias where one exists and a Roman-to-Devanagari transliteration otherwise. So *"Sharma ji, ₹500 udhari. Sahi hai?"* is spoken as *"शर्मा जी, 500 रुपये उधारी। सही है?"*.

**One parser for many scripts.** The Unicode blocks of the main Indic scripts share one layout, so every script is first shifted to Devanagari and then romanised (`app/indic.py`). This lets "ரமேஷுக்கு" (Tamil) or "રમેશ" (Gujarati) match a customer named *Ramesh*. Names with case endings ("-ukku", "-ne") match by prefix, and Tamil matching ignores voicing (க is both *k* and *g*).

A language's words are added only when that language is selected, so a word that means credit in Bengali (*baki*) never changes how a Hinglish question is read. The same romanisation is ported to JavaScript for Mitthu's wake name and commands, and a test checks that both implementations agree.

**Beta languages.** The eight beta languages were translated without a native speaker's review. Every one of their example sentences is checked automatically against the parser. Have a native speaker review the wording before using them in front of users.

## 10. Offline-First Design

Offline operation follows a **record now, transcribe later** model. Wispr Flow remains the only speech-to-text engine.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Recorded: Owner speaks with no connectivity
    Recorded --> Queued: WAV and spoken time saved to IndexedDB
    Queued --> Transcribing: Connection returns (online event or 30 s retry)
    Transcribing --> Queued: Still unreachable, item kept
    Transcribing --> ReadBack: Transcript cached on the item
    ReadBack --> Saved: Haan, saved with spoken time
    ReadBack --> Dropped: Nahi
    ReadBack --> Queued: Owner starts a fresh entry first
    Saved --> [*]
    Dropped --> [*]
```

- The server distinguishes "no internet" (`503 offline`) from other voice-service errors, so the browser keeps the recording instead of discarding it.
- A replayed read-back names the time it was spoken (*"Raat 1:54 ki entry: Geeta, ₹60 udhari. Sahi hai?"*). **Apni awaaz suno** plays the original recording before the owner confirms.
- Saved entries keep the time they were spoken, so dues ageing stays correct. The audit log records both the spoken and the confirmed time.
- The **service worker** caches the application shell, and the app keeps a snapshot of the last data, so the installed app opens and remains usable with no network. When the server itself is unreachable, typed entries are queued as well.

## 11. Data Model

```mermaid
erDiagram
    CUSTOMERS ||--o{ TXNS : "owes / pays"
    ITEMS ||--o{ TXNS : "moves stock"
    TXNS ||--o{ AUDIT : "is logged in"

    CUSTOMERS {
        int id PK
        text name UK
        text phone
        text aliases
    }
    ITEMS {
        int id PK
        text name UK
        text unit
        real price
        real stock
        real min_stock
        text expiry
        text aliases
    }
    TXNS {
        int id PK
        text ts "time spoken"
        text kind "udhari, payment, sale, stock_in"
        int customer_id FK
        int item_id FK
        real qty
        real amount
        text mode "cash or upi"
        text raw "what was said"
        text token "customer confirm link"
        int cust_confirmed
        int voided
    }
    AUDIT {
        int id PK
        text ts
        text actor "owner or customer"
        text action
        text ref
        text detail
    }
    SETTINGS {
        text k PK
        text v "first-report baseline"
    }
```

Trust scores, reorder suggestions, reminders and statements are computed from these tables on request; nothing additional is stored.

## 12. API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/status` | Whether the voice key and UPI id are configured, shop name, assistant name, demo mode, which AI tiers are on (`nlu`), whether a PIN is required |
| `POST` | `/api/transcribe` | Audio (base64 16 kHz WAV) to text through Wispr Flow. Returns `503 key_not_set`, `503 offline`, `413 too_long` or `429 rate_limited` when applicable |
| `POST` | `/api/parse` | Text to a draft with read-back and optional credit caution, a clarifying question, or a spoken answer. Optional `spoken_at` for offline entries and `lang` (one of the eleven codes) for the reply language. Replies carry `text` and a spoken form `say` |
| `POST` | `/api/commit` | Saves a confirmed draft, updates stock, writes the audit record, returns the WhatsApp link |
| `POST` | `/api/cancel` | Discards a draft |
| `POST` | `/api/void/{id}` | Cancels an entry, reverses its stock effect and logs it |
| `GET` | `/api/state` | Customers, dues, items, recent entries, stock flags |
| `GET` | `/api/audit` | Latest 50 audit records |
| `GET` | `/api/report?lang=` | Outstanding, ageing, collection time, confirmation rate, UPI share, stock flags, baseline change, summary (`speak`) and its spoken form (`say`) |
| `GET` | `/api/trust/{customer_id}?lang=` | Trust score, suggested limit and reasons in the chosen language |
| `GET` | `/api/reorder` | Items to order with suggested quantity and days of stock left |
| `GET` | `/api/reminder/{customer_id}?lang=` | Pre-filled WhatsApp reminder in the chosen language (404 if nothing is due) |
| `POST` | `/api/command` | A Mitthu command its word rules missed, understood by the AI tiers. Can only navigate, read the summary or pass a question on; never confirms or cancels |
| `POST` | `/api/login` | Owner PIN login (only when `OWNER_PIN` is set); rate limited to 5 tries per minute |
| `POST` | `/api/demo/reset` | Reloads the demo shop (only when `DEMO_MODE=1`; otherwise 404) |
| `GET` | `/s/{token}?lang=` | Printable account statement in the chosen language, by an unguessable per-customer link |
| `GET` / `POST` | `/c/{token}?lang=` | The customer's own confirmation page, in the language of the WhatsApp message (or `lang`) |
| `GET` | `/sw.js` | Service worker (served from the root so it can control the app) |

## 13. Technology Stack

| Layer | Technology | Rationale |
|---|---|---|
| Speech to text | Wispr Flow Voice API (REST), browser `SpeechRecognition` as a no-key fallback | Hackathon platform; dictionary hints for shop-specific names |
| Backend | Python 3.12, FastAPI, httpx, Uvicorn | Small, typed, async proxy to the voice API |
| Storage | SQLite (single file on a mounted volume) | Starts with one command and no external services |
| Parsing | Rule-based parser with per-language vocabularies, `difflib` fuzzy matching, phonetic keys, Indic-script transliteration | Deterministic and auditable; no key and no invented figures |
| Languages | Server reply templates (`app/i18n.py`), front-end message files (`frontend/src/locales`), explicit voice selection | Eleven languages without any translation service at run time |
| Front end | Vue 3, Vue Router (hash mode), Vite; plain CSS with design tokens | Design-heavy, motion-led interface with minimal dependencies |
| Offline | IndexedDB queue, hand-written service worker, web app manifest | No additional libraries |
| Speech output | Browser `speechSynthesis` (hi-IN) | Free and on-device |
| Messaging and payments | WhatsApp `wa.me` and UPI deep links | No paid messaging API; the owner stays in control |
| Packaging | Two-stage Dockerfile (Node build, Python runtime), Docker Compose | One-command start; same image deploys to any container host |
| Testing | pytest, Vitest, headless Chrome over the DevTools protocol | Backend, front-end logic and full browser flows |

## 14. Getting Started

### Prerequisites

- Docker with Docker Compose v2.
- A Chromium-based browser for the no-key microphone fallback. The microphone works on `localhost` or HTTPS only.

### Quick start

```bash
git clone https://github.com/Ritwik389/Vyapaar_Vaani.git
cd Vyapaar_Vaani
docker compose up --build
```

Open **http://localhost:3000**.
- The application starts and shows its main screen **without a `.env` file and without any real key**.
- A demo shop (7 items, 5 customers and several weeks of entries) is loaded on first run.
- Data is kept in `./data`.

### Enabling Wispr Flow voice

```bash
cp .env.example .env        # placeholder values are treated as unset, so this alone is safe
# edit .env and set WISPR_API_KEY
docker compose up -d
```

### Local development without Docker

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
(cd frontend && npm ci && npm run build)
.venv/bin/uvicorn app.main:app --port 3000

# front end with hot reload (API on port 3000 in another terminal)
cd frontend && npm run dev   # http://localhost:5173
```

## 15. Configuration

All settings are optional and are listed with placeholders in [`.env.example`](.env.example).

| Variable | Default | Description |
|---|---|---|
| `WISPR_API_KEY` | not set | Wispr Flow Voice API key. Held on the server only and never sent to the browser. |
| `SHOP_UPI_ID` | not set | UPI id used in payment links. Without it, messages state "UPI id not set". |
| `SHOP_NAME` | `Demo Kirana` | Shop name in the app, on customer pages and in messages. |
| `ASSISTANT_NAME` | `Mitthu` | Wake name of the voice navigator. |
| `PUBLIC_URL` | request URL | Public HTTPS base for customer confirmation links when deployed. |
| `DEMO_MODE` | off | `1` enables the "Demo data reset" control for public demonstrations. |
| `TRANSCRIBE_PER_MIN` | `30` | Maximum transcriptions per client IP per minute. |
| `TZ` | `Asia/Kolkata` | Time zone for ledger timestamps. |
| `PORT` | `3000` | Listen port inside the image (set automatically by most hosts). |
| `DB_PATH` | `data/vyapaarvaani.db` | SQLite location when running without Docker. |
| `HF_TOKEN` / `LLM_API_KEY` | not set | Turns on the cloud AI tier. A free Hugging Face token works with the default endpoint. |
| `LLM_BASE_URL` | `https://router.huggingface.co/v1` | Any OpenAI-compatible chat API (Groq, Gemini, OpenRouter...). |
| `LLM_MODEL` | `meta-llama/Llama-3.3-70B-Instruct` | Model for the cloud tier. |
| `LLM_PER_MIN` | `30` | Cloud AI calls per client IP per minute; over it, the edge AI or the rules answer. |
| `LOCAL_LLM_URL` | not set | Turns on the edge AI tier, e.g. `http://ollama:11434/v1` with `docker compose --profile edge up`. |
| `LOCAL_LLM_MODEL` | `qwen2.5:3b` | Model for the edge tier. |
| `OWNER_PIN` | not set | When set, the ledger, APIs and statements need the PIN once per device. Customer confirm links stay open. |

## 16. Deployment

The same image runs on any container host that terminates HTTPS, for example Render, Railway, Fly.io, or a virtual machine behind Caddy or Nginx. HTTPS is required for microphone access.

1. Create a web service from this repository's `Dockerfile`. The image listens on `$PORT` and defines a health check on `/api/status`.
2. Attach a persistent volume at **`/app/data`**; otherwise the ledger is reset on each deploy.
3. Set `PUBLIC_URL` to the service's HTTPS address. Optionally set `WISPR_API_KEY`, `SHOP_UPI_ID`, `SHOP_NAME`, and `DEMO_MODE=1` for a public demonstration.
4. Uvicorn runs with proxy headers enabled, so customer links are generated with `https://` behind the host's TLS proxy.

> **Note.** Set `OWNER_PIN` before putting real customers on a public URL. Without it (the default, for demos) anyone with the address can read the ledger, and the server logs a warning at start-up.

## 17. Testing and Quality Assurance

```bash
.venv/bin/python -m pytest tests -q     # 102 backend tests
cd frontend && npm ci && npm test       # 31 front-end tests
```

| Suite | Count | Coverage |
|---|---|---|
| `tests/test_parser.py` | 13 | Number words, intent detection, ambiguity, new customers |
| `tests/test_api.py` | 20 | End-to-end API flow, stock effects, voiding, customer page, queries, report, trust, reorder, reminder, statement, offline `spoken_at` |
| `tests/test_hardening.py` | 13 | Placeholder keys, HTML escaping, duplicate names, bounded drafts, rate limit, audio cap, `PUBLIC_URL`, demo reset, stock clamping |
| `tests/test_devanagari.py` | 5 | Hindi in Devanagari: transliteration, names, items, queries |
| `tests/test_nlu.py` | 13 | Cloud → edge → rules order, word numbers, no invented amounts, circuit breaker, JSON-mode fallback, new and existing names, Mitthu commands never confirm, **the cloud request contains no customer names, phones or customer list** |
| `tests/test_pages_privacy.py` | 18 | Confirm and statement pages in all eleven languages, Hinglish pages unchanged, translated server messages, owner PIN, PIN rate limit, phone numbers never sent to the browser, cloud engine recorded in the audit log |
| `tests/test_languages.py` | 20 | Credit, payment, sale and dues question in each of the nine non-Hinglish languages; complete reply templates; script helpers; replies, reports, trust reasons and reminders in the chosen language |
| `frontend/src/assistant/intents.test.js` | 13 | Wake name (including Devanagari and false triggers), commands, voice-activity detector, WAV writer |
| `frontend/src/offline.test.js` | 5 | Queue order, one item at a time, nothing lost while offline, single transcription, spoken-time label |
| `frontend/src/ui.test.js` | 4 | Identity tints, relative time, audit wording |
| `frontend/src/assistant/languages.test.js` | 6 | Romanisation parity with the server, wake name in other scripts, Mitthu commands in every language |
| `frontend/src/speech.test.js` | 3 | Voice selection per locale, Hinglish spoken as Hindi, per-language recognition locale |

**Verification performed:**

| Check | Result |
|---|---|
| Clean clone, `docker compose up --build`, no `.env` | Healthy; main screen served |
| Same with `.env.example` copied unchanged | Placeholders treated as unset; application works |
| Backend tests inside the image (Python 3.12) | Pass |
| `PORT` override, restart persistence, HTTPS links behind a proxy | Pass |
| Headless Chrome: credit → read-back → confirm → WhatsApp → customer confirmation → owner sees tick | Pass |
| Headless Chrome: sale, stock, credit caution, queries, new customer, void restores stock, Mitthu typed commands | Pass |
| Headless Chrome: offline entry queued and replayed with its spoken time; installed app opens with no network | Pass |
| Headless Chrome: microphone recording saved as audio in the offline queue when Wispr Flow is unreachable | Pass |
| Every screen at 360 px and 1440 px: no horizontal scroll, no console errors | Pass |
| Headless Chrome: first-run language chooser; Hindi and Hinglish read-backs handed to the speech engine as Devanagari text tagged `hi-IN`; Tamil reply and Tamil Mitthu command; all eleven languages render with no untranslated keys | Pass |
| All 77 example chips (7 per language × 11 languages) parse to an entry or an answer | Pass |

## 18. Security and Privacy

- **The API key never reaches the browser.** All Wispr Flow calls are proxied by the server.
- **Microphone use is explicit.**
  - Tap-to-talk records only while recording is visibly on.
  - Mitthu's microphone is closed until switched on, and its state is always shown.
  - Mitthu sends only speech segments for transcription. Transcripts not addressed to it are discarded unstored.
- **Customer-facing pages escape all values.** A cancelled entry cannot be confirmed, and repeated confirmations are not double-logged. They carry `noindex`, and links use random tokens (statements no longer use countable ids).
- **Optional owner PIN** (`OWNER_PIN`): signed HttpOnly cookie, 5 tries per minute, and changing the PIN logs every device out. The customer's confirm link stays open.
- **Phone numbers stay on the server.** WhatsApp links are built server-side; `/api/state` and `/api/report` no longer include phone numbers.
- **Cloud AI sees the minimum.** See section 7: masked names and phones, no customer list, no balances. The edge tier keeps everything on the shop's machine.
- **Abuse limits on a public URL:** per-IP transcription rate limit, audio size cap, text length cap, and a bound on unconfirmed drafts held in memory.
- **No silent edits.** Entries are voided, never deleted, and every change is attributed in the audit log.
- **Data residency.** Shop and customer data stay in the shop's own SQLite file. Obtain consent before storing real customer phone numbers.

## 19. Project Structure

```
.
├── app/
│   ├── main.py           REST API, read-back text, customer pages, rate limiting, demo reset
│   ├── parser.py         Text in any supported language → structured entry
│   ├── i18n.py           Replies in eleven languages, with separate spoken forms
│   ├── indic.py          Indic-script conversion (to Roman, to Devanagari, between scripts)
│   ├── db.py             SQLite schema, demo seed, transactional writes, audit log
│   ├── report.py         FIFO ledger, dues ageing, stock flags, baseline, spoken summary
│   ├── extras.py         Trust score, reorder, reminder, statement, shared page styles
│   └── wispr.py          Wispr Flow Voice API client
├── frontend/
│   ├── public/           Service worker, web app manifest, icon
│   └── src/
│       ├── App.vue       Application shell and layout
│       ├── i18n.js       Language choice, recogniser and voice locales
│       ├── locales/      On-screen and spoken text, one file per language
│       ├── offline.js    IndexedDB queue and replayer
│       ├── store.js      Shared state and actions
│       ├── audio.js      Recording and 16 kHz WAV conversion
│       ├── assistant/    Mitthu: VAD, wake-name, intents, controller
│       ├── components/   MicOrb, ReadBack, MitthuBar, KpiStrip, Icon
│       └── views/        Khata, Stock, Audit, Report, Customer
├── tests/                pytest suites
├── docs/screenshots/     Interface screenshots
├── Dockerfile            Two-stage build (Node → Python)
├── docker-compose.yml    One-command start on port 3000
├── .env.example          Every environment variable, with placeholders
└── CHANGES.md            Every difference from the design specification
```

## 20. Design Decisions

| Decision | Reason |
|---|---|
| Rule-based parser instead of a language model | Figures must be exact and reproducible; a shop ledger cannot tolerate invented numbers. |
| Confirmation before every save | Speech recognition will sometimes be wrong; a read-back makes errors visible at the moment they happen. |
| Void instead of delete | Disputes are settled from a record that cannot be quietly changed. |
| Customer confirmation by link | Both parties agree on the amount the same day, which builds a ledger usable as evidence. |
| Mitthu off by default | An always-open microphone in a busy shop would produce false wake-ups and privacy risk; wake-word products misactivate measurably often [6]. |
| Record now, transcribe later | Keeps Wispr Flow as the single transcription engine while ensuring nothing spoken offline is lost. |
| SQLite and deep links instead of hosted services | The application starts with one command and no paid accounts. |
| Vue with plain CSS tokens | The interface is motion- and design-led; the voice logic is framework-independent JavaScript. |

## 21. Known Limitations and Roadmap

**Known limitations**
- The Wispr Flow response field names (`text`, `detected_language`) follow the documentation and should be confirmed with a live call.
- Recognition accuracy on code-mixed speech in a noisy shop, and Mitthu's false wake-up rate, have not yet been measured on real devices.
- The eight beta languages have not been reviewed by native speakers, and their vocabularies cover the core entry words only.
- Spoken replies depend on the voices installed on the device; the chooser shows when a language has none.
- The prototype is single-shop; the optional owner PIN is a single shared PIN, not per-user accounts.
- The AI tiers have been tested with mocked model replies; accuracy on real speech has not been measured yet.
- Unconfirmed drafts are held in server memory and are lost on restart.
- It has been tested with 4 small business owners, but no long-term pilot has been run yet, so no impact on collections is claimed.

**Roadmap**
1. Field measurement: 20-sentence accuracy test, 20 wake-ups, and 5 minutes of shop talk for false wake-ups.
2. WebSocket streaming to Wispr Flow with short-lived client tokens, for lower latency.
3. Per-user accounts and multi-shop support.
4. Optional on-device speech fallback layered on top of the offline queue.
5. Price-list scanning, GST-ready invoices, and customer voice-note orders on WhatsApp.

## 22. References

1. Ministry of Statistics and Programme Implementation (MoSPI). *Quarterly Bulletin of Unincorporated Sector Enterprises (QBUSE)*, April–June 2026 press note.
2. Flourish Ventures. Corner-shop study of 200 kirana owners and 198 customers, reported 27 September 2022 (ANI/PNN, *Economic Times*).
3. IAMAI and Kantar. *Internet in India 2023*.
4. Medhi, I., Sagar, A. and Toyama, K. (2007). "Text-Free User Interfaces for Illiterate and Semiliterate Users." *Information Technologies and International Development*, 4(1), 37–50.
5. Medhi Thies, I. et al. (2011). "Designing Mobile Interfaces for Novice and Low-Literacy Users." *ACM Transactions on Computer-Human Interaction*, 18(1), Article 2.
6. Dubois, D. J. et al. (2020). "When Speakers Are All Ears: Characterizing Misactivations of IoT Smart Speakers." *Proceedings on Privacy Enhancing Technologies*, 2020(4), 255–276.
7. Javed, T. et al. (2023). "Svarah: Evaluating English ASR Systems on Indian Accents." *Interspeech 2023*, arXiv:2305.15760.

---

<div align="center">
Built for the Wispr Flow Voice Hackathon. Every deviation from the original design specification is documented in <a href="CHANGES.md">CHANGES.md</a>.
</div>
