# VyapaarVaani

**Say it once. VyapaarVaani writes it, confirms it with the customer, tracks the stock and keeps a record nobody can quietly change.**

A voice-first udhari (credit), stock and audit assistant for Indian kirana shops, built on the [Wispr Flow](https://wisprflow.ai) Voice API. The owner speaks in Hindi, English or a mix ("Sharma ji ka 500 udhari", "50 Parle-G aaye", "Ramesh ne 100 diye"). The app reads the entry back, saves it only after a "haan", sends the customer a WhatsApp confirm link with a UPI link, and answers questions out loud. A hands-free voice navigator, **Mitthu**, moves around the app on command. The mic keeps working without internet: recordings are saved on the phone and written up by Wispr Flow when the connection returns.

Wispr Flow voice hackathon · Track: Small Business

| Desktop | Phone |
|---|---|
| ![VyapaarVaani on a desktop: voice panel on the left, dues ledger on the right](docs/desktop.jpg) | ![VyapaarVaani on a phone](docs/phone.jpg) |

## Run it (one command, no keys needed)

```bash
docker compose up --build
```

Open **http://localhost:3000**.
- The app starts and shows its main screen **without a `.env` file and without any real key**.
- A demo shop (7 items, 5 customers, a few weeks of entries) loads on the first run.
- The data lives in `./data`.

The browser allows the microphone only on `localhost` or HTTPS.

**To turn on Wispr Flow voice:**
1. `cp .env.example .env`
2. Put your key in `WISPR_API_KEY`.
3. Run `docker compose up -d`.

Placeholder values in `.env.example` count as not set, so copying it unchanged is safe.

## What it does

**Voice entries, always confirmed**
- Udhari, payments, sales and stock-in by voice or typing. Names are matched against the shop's own customers and items, which are also sent to Wispr Flow as dictionary hints.
- Every entry is read back ("Sharma ji, ₹500 udhari. Sahi hai?") and saved only after **Haan**.
- Missing details get one short question ("Kitne rupaye?", "Ramesh ya Rakesh?"). Unknown names become new customers after a haan.
- Questions are answered from the database and spoken aloud: "Ramesh ka kitna baaki hai?", "kya mangwana hai?", "hisaab sunao".

**Udhari and payments**
- A WhatsApp message with a customer confirm page and a UPI payment link. The owner sees a tick once the customer confirms.
- Payments clear the oldest dues first (FIFO). Dues ageing shows the oldest first, with a one-tap "Yaad dilao" reminder.
- Trust score and credit caution: a simple 0–100 score with its reasons, plus a warning when an udhari would pass the suggested limit. The owner decides.
- A printable account statement for each customer.

**Stock**
- Sales and item udhari deduct stock automatically.
- Low-stock and 7-day expiry flags.
- Reorder suggestions from the last 14 days of sales.

**Audit**
- Entries are never deleted, only cancelled, and a cancel puts the stock back.
- Every addition, cancel, customer confirmation and offline entry is logged with its time and actor.

**Mitthu, the voice navigator**
- **Off by default.** The owner switches it on, and a dot shows its state (off, listening, awake, thinking, speaking).
- It responds only when called by name: "Mitthu, stock kholo", "Mitthu, Ramesh ka khata kholo", "Mitthu, hisaab sunao", "Mitthu, likho".
- It never saves an entry by itself. It sleeps after 10 quiet minutes, when the screen goes to the background, or when told "so jao".
- A typed command box and command chips do the same things without a mic or a key.

**Works offline**
- Without internet, a mic recording is saved on the phone (IndexedDB) with the time it was spoken. When the connection returns, Wispr Flow transcribes it.
- The read-back then says when it was said ("Raat 1:54 ki entry: …"), and "Apni awaaz suno" replays the recording. The entry is saved with its spoken time, and the audit log records both times.
- It is an installable app (PWA). Once visited, it opens with no connection, shows the last data, and queues new entries.

**No key? Still works.**
- Without a Wispr Flow key, the mic uses the browser's own speech recogniser (Chrome). Typing and the example chips always work.
- Without a UPI id, messages say "UPI id not set".

All numbers come from plain code over the shop's own ledger. No language model computes or invents figures.

## Settings

Every setting is optional; see `.env.example`.

| Variable | Default | What it does |
|---|---|---|
| `WISPR_API_KEY` | not set | Wispr Flow Voice API key. Kept on the server and never sent to the browser. |
| `SHOP_UPI_ID` | not set | UPI id used in payment links. |
| `SHOP_NAME` | `Demo Kirana` | Shop name in the app, on customer pages and in messages. |
| `ASSISTANT_NAME` | `Mitthu` | The voice navigator's wake name. |
| `PUBLIC_URL` | request URL | Public https base for customer confirm links when deployed. |
| `DEMO_MODE` | off | `1` shows a "Demo data reset" button (for public demos). |
| `TRANSCRIBE_PER_MIN` | `30` | Voice transcriptions allowed per visitor per minute. |
| `TZ` | `Asia/Kolkata` | Time zone for ledger times. |
| `PORT` | `3000` | Listen port. Hosts set it themselves; compose always maps 3000. |
| `DB_PATH` | `data/vyapaarvaani.db` | SQLite file; only matters when running without Docker. |

## Deploy

The same image runs on any Docker host that gives you HTTPS (Render, Railway, Fly.io, a VM behind Caddy). HTTPS is needed for the mic.
1. Create a web service from this repository's `Dockerfile`. The image listens on `$PORT` and has a health check on `/api/status`.
2. Mount a persistent disk at `/app/data`, or the ledger resets on every deploy.
3. Set `PUBLIC_URL` to the service's https address. Optionally set `WISPR_API_KEY`, `SHOP_UPI_ID`, `SHOP_NAME`, and `DEMO_MODE=1` for a public demo.
4. Uvicorn runs with proxy headers on, so confirm links come out as `https://`.

The prototype has no login and one shop. Keep the public demo on demo data, not real customer phone numbers.

## Tests

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
.venv/bin/python -m pytest tests -q          # 46 backend tests
cd frontend && npm ci && npm test            # 22 front-end tests
```

## 3-minute demo script (for the video)

| Time | Do and say |
|---|---|
| 0:00 | "Kirana owners give udhari all day and write it down later, or never." Show the Khata screen: dues by age, oldest first. |
| 0:15 | Tap the mic: "Sharma ji ka 500 udhari." It reads back; tap **Haan**. Tap **Customer ko WhatsApp bhejo**, open the confirm page, tap "Haan, sahi hai". Back in the app the entry has a tick. |
| 0:50 | "50 Parle-G aaye", then "do Maggi becha": open Stock and show the counts move and Maggi flagged low. "Ramesh ne 100 rupaye diye": his dues drop, oldest first. |
| 1:20 | "Raju ka 5000 udhari": it reads the credit caution. Say **Nahi**. |
| 1:35 | (Needs a Wispr Flow key.) Turn Wi-Fi off; the app keeps running on localhost. Speak "Sunita ka 200 udhari": "Save kar liya". Turn Wi-Fi on: "… ki entry: Sunita, ₹200 udhari. Sahi hai?" Tap **Apni awaaz suno**, then Haan. Show the `Offline boli gayi entry` row in Audit. |
| 2:15 | Switch Mitthu on: "Mitthu, stock kholo", "Mitthu, Raju ka khata kholo" (trust score), "Mitthu, hisaab sunao". "Mitthu, so jao": the dot goes grey. |
| 2:45 | Cancel a wrong entry: it shows in Audit and the stock comes back. Close on the pitch line. |

## Project layout

```
app/          FastAPI: main.py (routes), parser.py (Hinglish → entry), db.py, report.py, extras.py, wispr.py
frontend/     Vue 3 + Vite. src/offline.js (offline queue), src/assistant/ (Mitthu), public/sw.js (offline app)
tests/        pytest suites
docs/         screenshots
```

`CHANGES.md` lists every difference from the design spec.

## Status

**Verified:**
- 46 backend tests, locally on Python 3.10 and inside the Docker image on 3.12.
- 22 front-end tests.
- `docker compose up --build` from a clean clone with no `.env`, and again with `.env.example` copied unchanged.
- Health check, restart persistence, and the `PORT` override.
- Headless-Chrome runs of every screen at 1440px and 360px, with no horizontal scroll and no console errors.
- Flows tested in headless Chrome:
  - udhari → haan → WhatsApp → customer confirm → owner tick;
  - sale, payment and stock;
  - credit caution;
  - questions;
  - new customer;
  - cancel restores stock;
  - Mitthu typed commands;
  - offline text entry replayed with its spoken time;
  - the app opening offline from the service worker;
  - a fake-mic recording saved as audio in the offline queue when Wispr Flow is unreachable.

**Needs a real device or key:**
- A live Wispr Flow call: confirm the response field names `text` and `detected_language`.
- Real-mic accuracy on Hinglish in a noisy shop.
- Mitthu wake-ups (say its name 20 times, then play 5 minutes of shop talk).
- Mitthu switching itself off when Wi-Fi drops.
- A phone over HTTPS.
