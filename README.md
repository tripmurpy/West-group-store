# 🤖 Benny — The AI Customer Service Bestie for Gen Z

> **Forget robotic replies. Benny is your brand's most friendly, always-on customer service agent — built for the generation that can spot a corporate script from a mile away.**

<p align="center">
  <img src="document/assets/ui-chatbot.jpeg" alt="Benny Chat UI" width="700"/>
</p>

---

## ✨ Apa Itu Benny?

**Benny** adalah AI Customer Service Chatbot generasi berikutnya yang dirancang khusus untuk bisnis yang ingin terhubung dengan pelanggan Gen Z dan Millennial secara autentik. Bukan sekadar chatbot biasa — Benny hadir sebagai *digital bestie* yang memahami konteks bisnis kamu secara mendalam, merespons dengan gaya bahasa yang hangat, relatable, dan tetap profesional.

Benny dibangun di atas arsitektur **Retrieval-Augmented Generation (RAG)**, memastikan setiap jawaban bukan sekadar tebakan model — melainkan informasi yang akurat, relevan, dan bersumber langsung dari knowledge base bisnis kamu.

**Powered by Qwen Flash** — model bahasa generasi terbaru yang menghadirkan respons cepat, cerdas, dan efisien untuk skala enterprise sekalipun.

---

## 🎯 Dibuat untuk Apa?

Benny menjawab satu pertanyaan penting yang dihadapi bisnis modern:

> *"Bagaimana cara memberikan layanan pelanggan yang cepat, konsisten, dan terasa manusiawi — tanpa menambah beban tim support?"*

### Benny adalah solusinya. Benny bisa:

| Kemampuan | Detail |
|---|---|
| 💬 **Menjawab pertanyaan pelanggan** | FAQ, harga, menu, jadwal, kebijakan — semua dijawab akurat berdasarkan data bisnis kamu |
| 🧠 **Mengingat konteks percakapan** | Multi-turn conversation yang terasa natural, bukan satu arah |
| 🎨 **Beradaptasi dengan persona brand** | Tone, gaya bahasa, dan kepribadian bisa dikustomisasi penuh |
| ⚡ **Respons instan 24/7** | Tidak ada jeda, tidak ada antrean, tidak ada hari libur |
| 📚 **Belajar dari dokumen bisnis kamu** | Upload menu, SOP, FAQ — Benny akan membacanya dan menjawab berdasarkan konten tersebut |

---

## 🖼️ Tampilan Antarmuka

### Chat Interface — Clean, Modern & Gen Z-Friendly

<p align="center">
  <img src="document/assets/chat-3.jpeg" alt="Benny Live Chat" width="700"/>
</p>

### Benny in Action — Smart Reply System

<p align="center">
  <img src="document/assets/reply bot.jpeg" alt="Benny Reply System" width="700"/>
</p>

---

## 🏗️ Arsitektur RAG — Di Balik Kecerdasan Benny

Benny bukan sekadar wrapper LLM. Di balik layar, terdapat pipeline RAG yang terstruktur dan skalabel:

```
[ Dokumen Bisnis ]
       │
       ▼
[ Parsing & Chunking ]        ← Dokumen dipotong jadi potongan kecil yang bermakna
       │
       ▼
[ Qwen Embedding Model ]      ← Setiap potongan diubah jadi vektor numerik
       │
       ▼
[ Supabase pgvector Store ]   ← Vektor disimpan di database untuk pencarian cepat
       │
       ▼ (Saat User Bertanya)
[ Query Embedding ]           ← Pertanyaan user diubah menjadi vektor
       │
       ▼
[ Similarity Search (Top-K) ] ← Sistem mencari konteks paling relevan
       │
       ▼
[ Qwen Flash LLM ]            ← Konteks + pertanyaan → jawaban yang akurat & natural
       │
       ▼
[ Benny's Response 💬 ]
```

### Komponen Utama

| Layer | Teknologi | Peran |
|---|---|---|
| **Backend API** | Python 3.11 + FastAPI | Mengorkestrasi semua layanan, ultra-fast async |
| **Embedding** | Qwen Embedding Model | Mengubah teks jadi vektor semantik berkualitas tinggi |
| **Vector Store** | Supabase pgvector | Menyimpan & mencari embedding secara efisien |
| **LLM Engine** | **Qwen Flash** | Model utama yang menghasilkan respons akhir |
| **RAG Pipeline** | LangChain Orchestration | Menyatukan retrieval + generation dalam satu alur |
| **Frontend** | HTML / Tailwind CSS | UI chat yang responsif dan modern |

---

## ⚡ Kenapa Qwen Flash?

**Qwen Flash** dipilih bukan tanpa alasan:

- 🚀 **Blazing Fast** — Latensi rendah, cocok untuk real-time customer service
- 🧠 **Highly Capable** — Memahami konteks panjang dan nuansa bahasa Indonesia maupun Inggris
- 💰 **Cost-Efficient** — Performa tinggi dengan biaya inferensi yang kompetitif
- 🌏 **Multilingual** — Native support untuk Bahasa Indonesia dan bahasa regional lainnya

---

## 🚀 Cara Menjalankan

### 1. Clone Repository
```bash
git clone https://github.com/your-org/chatbots-store.git
cd chatbots-store
```

### 2. Setup Environment
```bash
python -m venv .venv
.\.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### 3. Konfigurasi Environment Variables
Buat file `.env` di root project:
```env
SUPABASE_URL=your-supabase-url
SUPABASE_KEY=your-anon-or-service-key
DASHSCOPE_API_KEY=your-qwen-api-key
```

### 4. Ingest Dokumen Bisnis
```bash
python backend/services/rag_engine.py
```

### 5. Jalankan Server
```bash
uvicorn backend.api.routes:app --reload
```

Server tersedia di `http://127.0.0.1:8000` 🟢

---

## 🔌 Integrasi API

Benny mengekspos endpoint yang sederhana dan siap pakai:

```http
POST /api/chat
Content-Type: application/json

{
  "message": "Hei, menu kopi apa yang paling recommended?",
  "session_id": "user-123"
}
```

**Response:**
```json
{
  "answer": "Hei! Rekomen banget coba Caramel Macchiato kita — best seller minggu ini! ☕ Mau hot atau iced?",
  "sources": ["menu.pdf - halaman 3"],
  "session_id": "user-123"
}
```

---

## 📁 Struktur Project

```
chatbots-store/
├── backend/
│   ├── api/
│   │   └── routes.py           # FastAPI endpoints
│   ├── services/
│   │   ├── llm_service.py      # Qwen Flash integration
│   │   ├── rag_engine.py       # RAG pipeline core
│   │   └── embedding_service.py
│   └── test_bestie.py          # Pengujian persona & RAG
├── document/
│   └── assets/                 # Screenshot & media
├── frontend/
│   └── index.html              # Chat UI
├── .env.example
├── requirements.txt
└── README.md
```

---

## 📊 Mengapa RAG, Bukan Fine-Tuning?

| | RAG (Benny) | Fine-Tuning |
|---|---|---|
| **Update data** | Instan — upload dokumen baru | Butuh retraining berjam-jam |
| **Akurasi** | Tinggi — berbasis sumber yang jelas | Bisa hallucinate |
| **Biaya** | Efisien | Mahal secara komputasi |
| **Transparansi** | Bisa lihat sumber jawaban | Black box |
| **Cocok untuk** | Bisnis dengan data yang sering berubah | Model dengan kebutuhan sangat spesifik |

---

## 🤝 Kontribusi

Kami terbuka untuk kontribusi! Cek `CONTRIBUTING.md` untuk panduan:
- Menambahkan fitur baru ke pipeline RAG
- Meningkatkan persona dan sistem prompt Benny
- Menulis test case & benchmarking performa

---

## 📜 Lisensi

Project ini dilisensikan di bawah **MIT License** — bebas digunakan, dimodifikasi, dan didistribusikan.

---

<p align="center">
  <strong>Built with ❤️ — Benny is not just a chatbot. Benny is your brand's best friend.</strong>
</p>
