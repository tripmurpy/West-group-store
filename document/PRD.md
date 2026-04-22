# PRD — graha-chatbot-cs

**Version:** 1.0.0
**Status:** Draft
**Author:** [Your Name]
**Last Updated:** 2026-04-22

---

## 1. Overview

### 1.1 Product Summary

**graha-chatbot-cs** adalah aplikasi web chatbot berbasis AI yang dirancang sebagai **Customer Service (CS) cerdas** dengan kemampuan Knowledge Base. Proyek ini dibuat sebagai **portfolio** yang ditujukan untuk audiens developer dan HRD.

### 1.2 Problem Statement

Proses CS tradisional membutuhkan agen manusia yang responsif 24/7. Dengan AI dan vector search, pertanyaan umum dapat dijawab secara otomatis, akurat, dan cepat — tanpa ketergantungan pada availability agen manusia.

### 1.3 Goals

| Goal | Metrik Sukses |
|------|--------------|
| Menjawab pertanyaan CS secara otomatis | Response accuracy ≥ 85% |
| Menampilkan portfolio yang imersif kepada HRD | Time-on-page > 2 menit |
| Mencari jawaban dari knowledge base dengan relevan | Cosine similarity ≥ 0.75 |
| Respon chatbot cepat | Response time < 3 detik |

---

## 2. Target Users

| User | Deskripsi |
|------|-----------|
| **Developer (Me)** | Membangun, mengelola, dan mendemonstrasikan sistem |
| **HRD / Recruiter** | Mengevaluasi kemampuan teknis melalui proyek nyata |

---

## 3. Features & Scope

### 3.1 In Scope

#### F1 — Chat Interface
- UI chat real-time dengan animasi Framer Motion
- Tampilan percakapan dengan bubble chat (user vs bot)
- Input teks dengan submit via Enter / tombol kirim
- Loading state saat bot sedang memproses

#### F2 — AI Response Engine
- Integrasi dengan **Qwen AI** via API
- Prompt engineering dengan konteks CS dan knowledge base
- Streaming response (opsional untuk UX yang lebih baik)

#### F3 — Knowledge Base (RAG)
- Upload dan simpan dokumen ke Supabase
- Dokumen di-embed menjadi vector menggunakan embedding model
- Vector search via **pgvector** di Supabase (PostgreSQL)
- Retrieval-Augmented Generation (RAG): jawaban dihasilkan berdasarkan konteks dokumen relevan

#### F4 — Session & History
- Simpan riwayat percakapan per session
- Tampilkan riwayat chat saat halaman di-refresh (opsional)

#### F5 — Portfolio Showcase
- Landing page yang memperkenalkan proyek
- Section: Tech Stack, Cara Kerja (arsitektur), dan Demo langsung

### 3.2 Out of Scope

- Autentikasi multi-user (login/register)
- Dashboard admin knowledge base (v1 cukup via Supabase Studio)
- Multi-bahasa UI
- Mobile native app

---

## 4. Tech Stack

### 4.1 Frontend

| Teknologi | Versi | Fungsi |
|-----------|-------|--------|
| React | ^18 | UI framework |
| Vite | ^5 | Build tool & dev server |
| Tailwind CSS | ^3 | Styling utility-first |
| Framer Motion | ^11 | Animasi UI |

**Status:** ✅ Sudah selesai

### 4.2 Backend

| Teknologi | Versi | Fungsi |
|-----------|-------|--------|
| Python | ^3.11 | Runtime |
| FastAPI | ^0.111 | REST API framework |
| Uvicorn | ^0.29 | ASGI server |
| LangChain / llama-index | opsional | RAG orchestration |
| httpx | ^0.27 | HTTP client untuk Qwen API |

### 4.3 AI / LLM

| Teknologi | Fungsi |
|-----------|--------|
| **Qwen AI** (Alibaba Cloud) | Model LLM utama untuk generate jawaban |
| Embedding model (Qwen / open-source) | Konversi teks ke vector untuk RAG |

### 4.4 Database & Infrastructure

| Teknologi | Fungsi |
|-----------|--------|
| **Supabase** (PostgreSQL) | Database utama, auth, storage |
| **pgvector** | Vector similarity search untuk RAG |
| Supabase Storage | Simpan file dokumen knowledge base |

---

## 5. Architecture

```
┌─────────────────────────────────────────────────────┐
│                  React + Vite (Frontend)             │
│           Tailwind CSS + Framer Motion               │
└───────────────────────┬─────────────────────────────┘
                        │ HTTP / REST
                        ▼
┌─────────────────────────────────────────────────────┐
│               FastAPI (Backend)                      │
│                                                      │
│  ┌──────────────┐     ┌───────────────────────────┐ │
│  │  /chat route │────▶│  RAG Pipeline             │ │
│  └──────────────┘     │  1. Embed user query      │ │
│                       │  2. Vector search Supabase│ │
│                       │  3. Build context prompt  │ │
│                       │  4. Call Qwen AI API      │ │
│                       └───────────────────────────┘ │
└───────────┬─────────────────────────┬───────────────┘
            │                         │
            ▼                         ▼
┌───────────────────┐      ┌──────────────────────────┐
│  Supabase         │      │  Qwen AI API             │
│  PostgreSQL +     │      │  (LLM & Embedding)       │
│  pgvector         │      └──────────────────────────┘
└───────────────────┘
```

---

## 6. API Design (Backend)

### `POST /api/chat`
Mengirim pesan user dan menerima balasan dari AI.

**Request:**
```json
{
  "session_id": "uuid-xxx",
  "message": "Apa jam operasional Graha?"
}
```

**Response:**
```json
{
  "reply": "Graha beroperasi Senin–Jumat pukul 08.00–17.00 WIB.",
  "sources": ["knowledge_doc_id_01"],
  "session_id": "uuid-xxx"
}
```

### `POST /api/knowledge`
Upload dokumen ke knowledge base.

**Request:** `multipart/form-data` dengan file `.pdf` / `.txt`

**Response:**
```json
{
  "status": "success",
  "chunks_indexed": 42
}
```

### `GET /api/health`
Health check endpoint.

---

## 7. Database Schema

### `documents` — Metadata dokumen knowledge base
```sql
CREATE TABLE documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title TEXT NOT NULL,
  source TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### `chunks` — Potongan teks + vector embedding
```sql
CREATE TABLE chunks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  embedding VECTOR(1536),  -- sesuaikan dimensi model
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX ON chunks USING ivfflat (embedding vector_cosine_ops);
```

### `sessions` — Riwayat percakapan
```sql
CREATE TABLE sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  messages JSONB DEFAULT '[]',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 8. User Stories & Acceptance Criteria

### US-01: Pengguna Mengirim Pertanyaan
> _Sebagai pengunjung, saya ingin mengirim pertanyaan dan mendapat jawaban relevan dari AI._

**Acceptance Criteria:**
- [ ] Input teks tersedia dan bisa disubmit
- [ ] Bot membalas dalam < 3 detik
- [ ] Jawaban berdasarkan konteks knowledge base (jika relevan)
- [ ] Loading indicator muncul selama proses

### US-02: Jawaban dari Knowledge Base
> _Sebagai pengguna, saya ingin bot menjawab berdasarkan dokumen yang sudah diinput._

**Acceptance Criteria:**
- [ ] Query di-embed dan dicari vector paling relevan
- [ ] Cosine similarity ≥ 0.75 untuk dianggap relevan
- [ ] Jika tidak ada dokumen relevan, bot menjawab dengan general knowledge

### US-03: HRD Melihat Arsitektur Sistem
> _Sebagai HRD, saya ingin memahami bagaimana sistem ini dibangun._

**Acceptance Criteria:**
- [ ] Landing page memiliki section arsitektur / tech stack
- [ ] Diagram alur kerja dapat dibaca dengan jelas
- [ ] Link ke GitHub repository tersedia

---

## 9. Timeline

| Fase | Task | Estimasi |
|------|------|----------|
| **Phase 1** | Setup FastAPI + Supabase + pgvector | 2 hari |
| **Phase 2** | RAG pipeline (embed + search) | 3 hari |
| **Phase 3** | Integrasi Qwen AI + endpoint `/chat` | 2 hari |
| **Phase 4** | Koneksi Frontend ↔ Backend | 2 hari |
| **Phase 5** | Polish UI, animasi, landing page | 2 hari |
| **Phase 6** | Testing, bug fix, deploy | 2 hari |
| **Total** | | **~13 hari** |

---

## 10. Success Metrics

| Metrik | Target |
|--------|--------|
| Response accuracy (manual eval) | ≥ 85% |
| Average response time | < 3 detik |
| Vector search precision | Cosine similarity ≥ 0.75 |
| HRD engagement (time-on-page) | > 2 menit |
| Zero critical bugs saat demo | 100% |

---

## 11. Risks & Mitigations

| Risiko | Dampak | Mitigasi |
|--------|--------|----------|
| Qwen API rate limit / downtime | Tinggi | Tambahkan fallback message; cache response umum |
| Kualitas embedding kurang akurat | Tinggi | Coba beberapa model embedding; evaluasi cosine similarity |
| pgvector lambat saat banyak data | Sedang | Gunakan IVFFlat index; batasi jumlah chunks per query |
| CORS error frontend-backend | Rendah | Konfigurasi `allow_origins` di FastAPI dari awal |
| Supabase free tier limit | Rendah | Monitor usage; portfolio tidak butuh scale besar |

---

## 12. Out of Scope (v1)

- ❌ Multi-user authentication
- ❌ Admin dashboard untuk manage knowledge base
- ❌ Voice input/output
- ❌ Multi-language support
- ❌ Deployment otomatis (CI/CD pipeline)

---

## 13. References

- [Supabase pgvector docs](https://supabase.com/docs/guides/ai/vector-columns)
- [FastAPI docs](https://fastapi.tiangolo.com/)
- [Qwen API docs](https://help.aliyun.com/zh/dashscope/)
- [LangChain RAG guide](https://python.langchain.com/docs/use_cases/question_answering/)

---

*PRD ini dibuat untuk keperluan portfolio — graha-chatbot-cs.*