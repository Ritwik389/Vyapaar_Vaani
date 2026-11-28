# Changes from the spec

The spec (`VyapaarVaani_v2_offline.md`, section 20) is the source of truth. This file lists every place where the code differs from it, and why. These files are byte-for-byte the same as the spec:

- `app/report.py`
- `frontend/src/offline.js`, `store.js`, `api.js`, `speech.js`, `audio.js`, `router.js`
- `frontend/src/assistant/*`
- `frontend/package.json`, `vite.config.js`
- `tests/test_api.py`, `tests/test_parser.py`
- `frontend/src/offline.test.js`, `frontend/src/assistant/intents.test.js`

## Backend

| Change | Where | Why |
|---|---|---|
| `.env.example` placeholders (`your_…`, `yourshop@upi`) count as not set | `wispr.api_key()`, `main.env_value()` | Hackathon rule: the app must work with no real keys. Without this, `cp .env.example .env` made the app report "Wispr ON", and every voice call then failed with 401. |
| The customer confirm page escapes every value | `main.confirm_page`, `customer_page` | Customer names come from speech and were put into HTML raw, which allowed script injection. |
| A cancelled entry can't be confirmed by the customer, and confirming twice logs once | `customer_page`, `customer_confirm` | The audit log must not show a customer confirming a voided entry, or confirming the same entry twice. |
| A new customer or item named in two drafts reuses the first row | `commit` | The second commit used to crash with `IntegrityError` (500) on the UNIQUE name. |
| Unconfirmed drafts are capped at 200 (oldest dropped) | `DRAFTS`, `MAX_DRAFTS` | Memory stays bounded on a public URL. |
| `/api/transcribe` has a per-IP rate limit (`TRANSCRIBE_PER_MIN`, default 30) and a cap of about 3 MB on audio | `rate_limited`, `MAX_AUDIO_B64` | On a public deployment, strangers can't burn the Wispr quota or send huge bodies. They get a Hinglish 429 or 413. |
| Text is capped at 500 chars, and `languages` at 5 entries | `Text`, `Audio` models | Input bounds. |
| `PUBLIC_URL` overrides the base of confirm links; uvicorn trusts proxy headers | `public_base`, Dockerfile `CMD` | Behind a host's TLS proxy, customer links must be `https://` on the public domain. |
| `DEMO_MODE=1` enables `POST /api/demo/reset` and a reset button; `/api/status` has `demo_mode` | `demo_reset` | Lets reviewers of a public demo start from the clean demo shop. It returns 404 when off. |
| `/sw.js` is served from the root; `index.html` and `sw.js` are sent `no-cache` | `service_worker`, `index` | A service worker can only control `/` if it is served from `/`. With no-cache, a new deploy shows at once. |
| The demo seed starts Maggi at 18 instead of 8 | `db.init` | The seed sells 10 Maggi, so the spec's seed left stock at **−2**. Starting at 18 leaves 8, which is still below the minimum of 12, as the spec's test expects. |
| Reorder treats negative stock as an empty shelf | `extras.reorder` | Stops "−2.8 din ka bacha" showing up when more was sold than recorded. |
| Recent entries carry the item's `unit` | `/api/state` query | The UI shows "4 kg Aloo" instead of "4 Aloo". |
| The statement page is restyled to match the app and has a Print button. "Customer confirmed" shows `haan` instead of a tick glyph | `extras.statement_html`, `PAGE_CSS` | Same look as the app. The tick glyph read as an emoji. |
| The parser transliterates Devanagari words and matches names on a phonetic key; known Hindi words are replaced only as whole words | `app/parser.py` (`transliterate`, `phonetic`, `tokenize`, `best_match`) | Seen while testing: the browser's hi-IN recogniser returned "शर्मा जी की 500 उधारी", and a new customer called "Ji" was created because names stayed in Devanagari. Replacing substrings also broke names such as "दिनेश" (it contains "ने"). |
| Dependencies pinned to tested versions | `requirements.txt` | Docker builds are reproducible. The spec had `>=` only. |

## Docker

| Change | Why |
|---|---|
| `npm ci` when `package-lock.json` exists; the lockfile is committed | Reproducible front-end build (spec checklist item). |
| `CMD` listens on `${PORT:-3000}` with `--proxy-headers` | Same image runs on Render, Railway or Fly, which set `$PORT`. |
| `HEALTHCHECK` on `/api/status` | `docker compose ps` shows healthy, and hosts can restart a stuck container. |
| Compose has `name: vyapaarvaani` | The repo folder name has a space. |
| Compose has `TZ=Asia/Kolkata` | Spec 23.1: ledger times were UTC inside Docker. |
| Compose has `restart: unless-stopped` and passes through `PUBLIC_URL`, `DEMO_MODE`, `TRANSCRIBE_PER_MIN` and `TZ` | Deployment settings. |
| `.dockerignore` also excludes `.venv/` and `.DS_Store` | `COPY . .` would otherwise copy a local virtualenv into the image. |

## Front end

The logic modules are unchanged (see the list at the top). Changes are to the UI layer only.

- **Redesign ("warm kirana")** of `App.vue`, `style.css`, every view and every component. The behaviour and API calls are the same as the spec.
  - Turmeric is the one hue, cream is the ground, and indigo is the ink. Surfaces are flat with 1px rules.
  - KPIs are shown as type.
  - On desktop, a sticky voice panel sits on the left. On a phone, tabs are pinned to the bottom.
- **`MicOrb.vue`**: same flow as the spec (Wispr, then the offline queue, then the browser fallback), plus a live waveform, a timer, an automatic stop at 60 s, a "thinking" ring, and clearer error messages from the browser recogniser.
- **`ReadBack.vue`**: same controls (haan/nahi, WhatsApp, "Apni awaaz suno", "Aage badho"), plus `aria-live` and an idle hint.
- **`MitthuBar.vue`**: same switch and typed box, plus tappable command chips.
- **New:**
  - `ui.js`: tints, labels, relative time, online flag, last-data snapshot.
  - `Icon.vue`: SVG icons.
  - `KpiStrip.vue`.
  - `public/sw.js`, `manifest.webmanifest`, `icon.svg`.
- **Offline open** (spec roadmap item "installable offline app with a service worker"). The service worker caches the app shell. If the server can't be reached, the app shows the last saved copy of the data, and new entries go into the spec's offline queue.
- Screens refetch when `store.version` changes, so Stock, Audit and Report stay fresh after a commit.
- The app also refetches when the tab becomes visible again, so a customer's WhatsApp confirmation shows up on return.
- On a phone, choosing a tab scrolls the screen into view.

## Tests added

- `tests/test_hardening.py`: 13 tests, one for each backend change above.
- `tests/test_devanagari.py`: 5 tests, for Hindi in Devanagari.
- `frontend/src/ui.test.js`: 4 tests.

Totals: 51 backend and 22 front-end tests.
