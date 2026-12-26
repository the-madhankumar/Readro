# Readro

### Read deeply. Understand better. Remember longer.

**Read More Books** is an AI-powered reading companion designed to help people go beyond simply reading pages. It helps readers understand unfamiliar vocabulary, explore difficult concepts, and discover meaningful connections between ideas and events across an entire book.

Reading isn't just about finishing a book. It's about understanding what you're reading.

---

## The Problem

Have you ever encountered an unfamiliar word, a complicated idea, or a reference to something that happened several chapters earlier while reading a book?

You might:
- Leave the book to search for a word's meaning.
- Lose your reading flow while trying to understand a difficult passage.
- Forget an important concept introduced several chapters ago.
- Remember a particular event but struggle to connect it with what you're reading now.

Traditional PDF readers help you read. General-purpose AI chatbots can answer questions, but they often lack the structured context of your reading journey.

**Read More Books aims to bridge that gap.**

## The Vision

A reading environment where understanding happens alongside reading.

Instead of treating every question as an isolated conversation, Read More Books builds contextual knowledge from the book as you read.

Imagine reading a novel and encountering a mysterious symbol. You can ask:

> Why is this symbol important? Didn't something similar happen earlier in the story?

Rather than relying only on the current page or matching a few keywords, the application retrieves semantically relevant passages from earlier in the book and uses them to construct an informed explanation.

The goal is to make reading more engaging, contextual, and meaningful.

## Core Features

### 1. A Distraction-Free Reading Experience
- Import and read PDF books.
- Navigate through pages and chapters.
- Track reading progress.
- Select and highlight passages.
- Continue reading from where you left off.

### 2. Context-Aware Vocabulary Assistant

Understand unfamiliar words and expressions without leaving your reading environment.

- Contextual word meanings.
- Simple explanations.
- Synonyms and antonyms.
- Example sentences.
- Idioms, phrases, and grammatical explanations.

### 3. Concept Understanding

Explore difficult ideas and passages through an AI-powered assistant.

- Explain complicated passages in simple language.
- Break down unfamiliar concepts.
- Understand the author's reasoning.
- Explore implications and examples.
- Ask follow-up questions.

### 4. Semantic Connections Across the Book

One of the central ideas behind Read More Books.

A passage on the current page may be connected to an event many pages earlier, even when they use completely different words.

The application uses semantic embeddings to retrieve relevant passages based on meaning rather than depending exclusively on keyword matching.

### 5. Personal Reading Workspace

- No mandatory account creation.
- Manage your personal book library.
- Save useful explanations.
- Preserve reading progress.
- Keep locally stored reading data in the browser.

---

## How It Works

Read More Books follows a retrieval-augmented reading architecture.

```mermaid
flowchart TD
    A[Import PDF] --> B[PDF Text Extraction]
    B --> C[Page Text Storage]
    C --> D[Passage Chunking]
    D --> E[Generate Embeddings]
    E --> F[Semantic Index]

    G[Reader Asks a Question] --> H[Query Embedding]
    H --> I[Semantic Retrieval]
    F --> I
    I --> J[Context Assembly]
    J --> K[Concept Agent]
    K --> L[Grounded Explanation]
    L --> M[Page References]
```

### Step 1: Document Processing

When a reader imports a PDF, its text is extracted page by page.

The extracted content is divided into smaller passages to support more precise retrieval.

### Step 2: Semantic Indexing

Each passage is converted into a numerical representation called an embedding.

These embeddings allow the application to find passages with related meanings, even when they do not share the same keywords.

### Step 3: Context Retrieval

When a reader asks a question:

1. The question is converted into an embedding.
2. Relevant passages are retrieved from the book's semantic index.
3. The results are filtered using the reader's current page to prevent unintended spoilers.
4. The original passage text is collected from storage.
5. Relevant passages are assembled into context.

### Step 4: AI Explanation

The assembled context is provided to the appropriate AI agent.

The agent generates an explanation grounded in the retrieved book content and provides page references wherever possible.

**An important distinction:** Embeddings help identify relevant passages; they do not independently understand the complete narrative. The quality of the final explanation depends on retrieval, context assembly, and the reasoning model working together.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React.js |
| Browser Storage | IndexedDB |
| Local Database Abstraction | Dexie.js |
| Backend | Python, FastAPI |
| PDF Extraction | PyMuPDF |
| Embedding Model | Sarvam EmbeddingGemma 2 |
| AI Agents | Sarvam Managed Agents |
| Reasoning Model | Sarvam-105B |
| Persistent Backend Storage | SQLite |
| Vector Retrieval | NumPy-based cosine similarity (initial implementation) |

*The stack describes the intended architecture; individual components may change during development.*

## Architecture Principles

### Local-first experience

Reading should not depend on an active AI connection.

The browser stores the reader's original PDF, reading progress, and other local reading data using IndexedDB.

### No mandatory signup

Users can begin reading without creating an account.

An anonymous workspace identifier can associate browser sessions with backend processing data when required.

### Semantic-first retrieval

Meaning-based retrieval is the primary approach for discovering relationships between passages.

Keyword search can supplement retrieval, but should not replace semantic understanding.

### Context before generation

The AI agent should receive relevant evidence instead of the entire book.

This reduces unnecessary context, improves relevance, and helps control API usage.

### Evidence-based explanations

The system should distinguish between:
- Information explicitly stated in the book.
- Interpretations inferred from the supplied passages.
- Examples generated by the AI.

The application should acknowledge when retrieved context is insufficient.

---

## Project Structure

```text
read-more-books/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── features/
│   │   │   ├── reader/
│   │   │   ├── vocabulary/
│   │   │   └── assistant/
│   │   ├── services/
│   │   └── hooks/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── services/
│   │   ├── retrieval/
│   │   ├── database/
│   │   └── config.py
│   └── requirements.txt
│
├── docs/
│   └── architecture.md
│
└── README.md
```

*Illustrative structure; update it to match the actual repository.*

---

## Getting Started

### Prerequisites

- Node.js and npm
- Python 3.10+
- A Sarvam API key

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/read-more-books.git

cd read-more-books
```

### 2. Configure the backend

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment:

**Windows**
```bash
.venv\Scripts\activate
```

**Linux / macOS**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
SARVAM_API_KEY=your_sarvam_api_key
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

### 3. Configure the frontend

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Open the local URL displayed by the frontend development server.

*The commands above assume the corresponding entry points and configuration files are present in your repository.*

---

## Privacy and Data Handling

Read More Books is designed around a local-first reading experience.

- No mandatory signup.
- Original PDF files can remain in browser storage.
- Backend processing may require transmitting document content.
- AI features require an internet connection.
- Sarvam API credentials remain on the backend.
- Users should be informed when their content is sent for AI processing.

Local browser storage is not a substitute for a backup. Clearing browser data or changing devices may make locally stored books unavailable.

---

## Project Roadmap

- [ ] Build the reading workspace and PDF viewer.
- [ ] Implement local PDF storage using IndexedDB.
- [ ] Implement page-by-page text extraction.
- [ ] Implement passage chunking.
- [ ] Integrate Sarvam EmbeddingGemma 2.
- [ ] Implement semantic passage retrieval.
- [ ] Build the Vocabulary Agent.
- [ ] Build the Concept Agent.
- [ ] Implement contextual explanations with page references.
- [ ] Add spoiler-aware retrieval.
- [ ] Implement saved explanations and reading progress.
- [ ] Test with fiction and non-fiction books.

---

## Why Read More Books?

We often finish books without fully understanding or remembering everything we read.

Read More Books explores a different approach: instead of treating reading and learning as separate activities, bring them together in one environment.

**Read a page. Explore an idea. Connect it to something you read earlier. Understand the bigger picture.**

---

## Built With Sarvam

This project is being developed for the **Sarvam Year-End Hackathon 2026**, exploring the use of Sarvam's AI capabilities to create a more contextual and intelligent reading experience.

---

**Read More Books — Because reading more matters, but understanding more matters even more.**