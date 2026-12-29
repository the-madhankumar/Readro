# Readro

### Read deeply. Understand better. Remember longer.

**Readro** is a Chrome Side Panel reading companion built for low-time shipping. Instead of building a standalone React web app and custom PDF viewer from scratch, Readro pairs Chrome's native PDF viewer with a compact **Manifest V3 Side Panel** backed by **FastAPI** and **Sarvam Managed Agents**.

Readers keep the book open on the left while using three focused side-panel workflows on the right: **Vocabulary**, **Concept**, and **Glossary**.

---

## Why We Pivoted to a Chrome Extension

- **Deadline reality:** Building a full SPA, custom PDF canvas, and local Dexie/IndexedDB sync took too long for submission day.
- **Native reader reuse:** Chrome already renders local `file://` PDFs out of the box.
- **Backend-first architecture:** Keeping FastAPI, SQLite, and Sarvam Managed Agents as the core allowed us to ship an unpacked extension in minutes.
- **No store review delay:** Loaded unpacked via `chrome://extensions` for live demos.

---

## Core Features

### 1. Page Prefetch & Hard-Word Extraction
- Reads the active `file://` PDF tab URL (or accepts a manual local `pdf_path`), `page_no`, and OCR `language` (`en-IN`, `hi-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `bn-IN`, `mr-IN`, `gu-IN`).
- Runs the backend workflow (`word_grab` → `vocab` → `save_word` → `summary`) to extract and save hard words before the reader manually searches them.

### 2. Vocabulary Tab (UI-Rendered)
- Sends `{ "prompt": "<word>" }` to `/vocab/ask`.
- Renders a structured side-panel card view (not raw JSON): word header, part of speech/pronunciation, **Indian language meanings** (`hi`, `ta`, `te`, `kn`, `ml`, `bn`, `mr`, `gu`), contextual/simple meaning, example, and synonyms.

### 3. Concept Tab (UI-Rendered)
- Sends `prompt` as a query parameter to `POST /concept/concept`.
- Renders `structured_output` (with JSON-fence fallback from `content`) into concept sections: definition, explanation, key points, examples, related terms, prerequisites, and takeaway.

### 4. Glossary Tab (Prefetched & Deletable)
- Displays prefetched words in a clickable list with a badge count (cached in `chrome.storage.local`).
- Clicking any word opens it in the **Vocabulary** tab and triggers a lookup.
- Syncs via `GET /glossary/glossry` (when cache is empty or after prefetch fallback) and supports deleting entries via `DELETE /glossary/word` + `WordRepo.delete_word()`.

---

## How It Works

```mermaid
flowchart LR
    A[Chrome PDF Tab file://] --> B[Side Panel sidepanel.html / sidepanel.js]
    B -->|POST /pages/prefetch| C[FastAPI Backend]
    B -->|POST /vocab/ask| C
    B -->|POST /concept/concept| C
    B -->|GET /glossary/glossry| C
    B -->|DELETE /glossary/word| C

    C --> D[PyMuPDF Page Extraction]
    C --> E[Sarvam Managed Agents]
    C --> F[(SQLite Repos: WordRepo, AgentRepo, SessionRepo, Summaries)]
    B <-->|chrome.storage.local| G[Cached Path, Page, Language, Glossary]
```

---

## API Contract

| Endpoint | Method | Input | Purpose |
|---|---|---|---|
| `/pages/prefetch` | `POST` | JSON `{ pdf_path, page_no, language }` | Extract page, run pipeline, save hard words & summary |
| `/vocab/ask` | `POST` | JSON `{ prompt }` | Look up a single word with Indian language meanings |
| `/concept/concept` | `POST` | Query `?prompt=...` | Explain a concept or passage in structured form |
| `/glossary/glossry` | `GET` | None | Fetch saved glossary list (`total`, `glossary`) |
| `/glossary/word` | `DELETE` | JSON `{ word }` | Delete a word from `WordRepo` |

---

## Technology Stack

| Layer | Technology |
|---|---|
| Extension UI | Chrome Manifest V3 Side Panel (`sidepanel.html`, `sidepanel.js`, `background.js`) |
| Extension Storage | `chrome.storage.local` |
| Backend | Python, FastAPI |
| PDF Extraction | PyMuPDF (`fitz`) |
| Agents & Models | Sarvam Managed Agents |
| Persistence | SQLite (`WordRepo`, `AgentRepo`, `AgentSessionRepo`, `SummaryRepo`) |

---

## Project Structure

```text
readro/
├── backend/
│   ├── app/
│   │   ├── agents/          # Orchestrator & Sarvam Managed Agents
│   │   ├── api/             # vocab_router, concept_router, glossary_router, prefetch
│   │   ├── db/              # WordRepo (get_word, get_words, save_word, delete_word)
│   │   └── workflows/       # word_grab -> vocab -> save_word -> summary
│   └── requirements.txt
├── extension/
│   ├── manifest.json        # MV3 sidePanel, storage, host_permissions, single icon
│   ├── background.js        # openPanelOnActionClick: true
│   ├── sidepanel.html       # Dark reading UI + 3 tabs
│   ├── sidepanel.js         # Endpoint extractors, UI renderers, glossary cache
│   └── icons/
│       └── logo.png
└── README.md
```
### Vocabulary Lookup
| Word & Meaning | Indian Languages | Context & Examples |
| :---: | :---: | :---: |
| <img src="docs/vocab.png" alt="Vocabulary lookup view" width="240" /> | <img src="docs/vocab2.png" alt="Indian language meanings" width="240" /> | <img src="docs/vocab3.png" alt="Vocabulary examples and synonyms" width="240" /> |

### Concept Explorer
| Overview | Breakdown | Related Terms |
| :---: | :---: | :---: |
| <img src="docs/concept.png" alt="Concept explanation overview" width="240" /> | <img src="docs/concept2.png" alt="Concept key points and steps" width="240" /> | <img src="docs/concept3.png" alt="Concept related terms and takeaway" width="240" /> |

### Prefetched Glossary
<img src="docs/glossary.png" alt="Prefetched glossary list" width="280" />

### Demo Video

<p align="center">
  <video
    src="docs/demo.mp4"
    poster="docs/demo-poster.jpg"
    controls
    muted
    autoplay
    loop
    playsinline
    preload="metadata"
    width="720"
  ></video>
</p>


---

## Quick Start

### 1. Start the backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create `.env`:
```env
SARVAM_API_KEY=your_sarvam_api_key
```

Run FastAPI (with CORS enabled for `chrome-extension://*` / local dev):
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Load the Chrome Extension
1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select `extension/`.
3. Open a local PDF (`file:///...`), click the **Readro** toolbar icon to open the side panel, set the page and OCR language, and click **Upload & enrich**.

---

## Known Limitations & Notes

- **Local-path coupling:** `/pages/prefetch` currently expects a path accessible to the FastAPI host machine (same-machine dev/demo setup).
- **SQLite connection lifecycle:** Avoid closing shared repo connections inside `finally` blocks during request handling; manage connections per-request or across app lifespan.
- **Privacy:** Book text and queries are sent to your local FastAPI backend and Sarvam APIs; keep `SARVAM_API_KEY` on the server side.

---

## Built With Sarvam

Developed for the **Sarvam Year-End Hackathon 2026**.