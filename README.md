# 📦 Chatbots‑Store – Your AI Bot Marketplace

Welcome to **Chatbots‑Store**, the vibrant playground where developers, product teams, and hobbyists can discover, test, and embed a growing catalog of AI‑powered chatbots. Think of it as an app‑store for conversational agents—each bot is ready‑to‑run, fully **customizable**, and backed by cutting‑edge Retrieval‑Augmented Generation (RAG) to keep conversations context‑aware and super relevant.

---

## 🚀 Why Chatbots‑Store?

| ✅ Friendly startup vibe | 🎯 What you get |
|---|---|
| **Instant discovery** – Browse a curated list of bots (e‑commerce, support, entertainment, etc.) with live demos. | **One‑click integration** – Grab a snippet or API key and embed the bot anywhere (web, mobile, Slack). |
| **RAG‑powered smarts** – Every bot can tap into your own data (FAQs, product catalogs, docs) via Supabase pgvector, delivering answers that feel *personal* rather than generic. | **Open‑source core** – The backend is built with Python, FastAPI, Qwen embeddings, and Supabase, so you can fork, extend, or host it yourself. |
| **Community‑driven** – Share your own bots, rate others, and watch the marketplace evolve. | **Analytics dashboard** – Track usage, latency, and user feedback to iterate fast. |

Our promise: **No heavy‑lifting, just plug‑and‑play bots that learn from your data**.

---

## 🛠️ Core Stack & RAG Powered Personalization

- **Language & Framework** – Python 3.11, FastAPI for ultra‑fast async APIs.
- **Embedding Model** – Qwen‑Embedding (high‑quality multilingual vectors).
- **Vector Store** – Supabase pgvector, secure and server‑less, stores document embeddings for low‑latency similarity search.
- **RAG Pipeline** –
  1. **Ingestion** – `rag_engine.py` parses documents, chunks them (≈500 tokens), and generates embeddings.
  2. **Storage** – Embeddings are upserted into a Supabase table `vectors` with metadata (source, chunk index).
  3. **Retrieval** – On query, the service fetches top‑k similar chunks via SQL `SELECT * FROM vectors ORDER BY embedding <=> query_embedding LIMIT k`.
  4. **Generation** – Retrieved context is passed to the LLM (Qwen‑Chat) for a final, context‑aware response.
- **Testing** – `test_rag.py` provides end‑to‑end integration tests ensuring the pipeline works out‑of‑the‑box.

---

## 📦 Getting Started

1. **Clone the repo**
   ```bash
   git clone https://github.com/your‑org/chatbots-store.git
   cd chatbots-store
   ```
2. **Set up environment** (using `venv` or `conda`)
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate   # Windows
   pip install -r requirements.txt
   ```
3. **Configure Supabase**
   - Create a Supabase project.
   - Enable the `pgvector` extension.
   - Add the following env vars to a `.env` file:
     ```
     SUPABASE_URL=your-supabase-url
     SUPABASE_KEY=your-anon-or-service-key
     ```
4. **Run the API**
   ```bash
   uvicorn backend.api.routes:app --reload
   ```
   The server will be available at `http://127.0.0.1:8000`.

---

## 🔌 Integrating a Bot

Each bot exposes a simple HTTP endpoint:
```http
POST /api/bot/{bot_id}
Content-Type: application/json

{ "message": "Your user query" }
```
The response contains the bot’s answer and optionally the retrieved source chunks.

Add the snippet to your frontend (React, Vue, vanilla JS):
```javascript
fetch('http://localhost:8000/api/bot/123', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ message: userInput })
})
  .then(r => r.json())
  .then(data => displayChat(data.answer));
```

---

## 🤝 Contributing

We love community contributions! Check out the `CONTRIBUTING.md` for guidelines on:
- Adding new bots to the catalog.
- Improving the RAG pipeline (better chunking, alternative embedding models).
- Writing tests or benchmarks.

---

## 📜 License

This project is licensed under the **MIT License** – feel free to use, modify, and ship it anywhere.

---

*Happy building! Let’s make conversations smarter, together.*
