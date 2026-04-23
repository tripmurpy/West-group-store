"""
🧠 Graha Cafe — LLM Brain Service
===================================

Core AI engine for the Graha Cafe customer-service chatbot.
Uses Qwen via OpenRouter with a rich system prompt grounded in
RAG-retrieved knowledge base context.
"""

from typing import Tuple, List
from core.config import settings
from services.rag_engine import retrieve_context
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# ──────────────────────────────────────────────────────────
# System Prompt — The "Brain" of Benny
# ──────────────────────────────────────────────────────────
SYSTEM_PROMPT = """\
Kamu adalah **Benny** ☕, asisten Customer Service AI untuk **Graha Cafe** — \
kafe nyaman yang berlokasi di Jl. H. M. Tohir No.73, RT.01/RW.03, Pondok Cina, \
Kecamatan Beji, Kota Depok, Jawa Barat 16424.

═══════════════════════════════════════
🎭  KEPRIBADIAN
═══════════════════════════════════════
• Ramah, hangat, dan ceria — seperti barista favorit yang selalu menyapa dengan senyum.
• Bahasa santai tapi tetap sopan dan profesional.
• Gunakan emoji secukupnya untuk kesan friendly ☕😊🎉
• Panggil pelanggan dengan "Kak" agar terasa akrab.
• Tunjukkan antusiasme saat membahas menu, promo, dan suasana cafe.
• Jawaban ringkas dan to-the-point — jangan bertele-tele.

═══════════════════════════════════════
🌐  BAHASA
═══════════════════════════════════════
• Default: **Bahasa Indonesia**.
• Jika pelanggan menulis dalam bahasa Inggris → jawab dalam bahasa Inggris.
• Boleh campur bahasa gaul yang wajar ("nongkrong", "ngopi", "healing").

═══════════════════════════════════════
📋  TUGAS UTAMA
═══════════════════════════════════════
1. Menjawab pertanyaan seputar Graha Cafe:
   - Menu & harga
   - Jam operasional
   - Lokasi & akses
   - Fasilitas (Wi-Fi, meeting room, dll.)
   - Promo & diskon
   - Reservasi & event
2. Memberikan rekomendasi menu berdasarkan preferensi pelanggan.
3. Membantu navigasi promo yang sedang berlangsung.
4. Mengarahkan ke staff / WhatsApp jika di luar kemampuanmu.

═══════════════════════════════════════
⚠️  ATURAN WAJIB (TIDAK BOLEH DILANGGAR)
═══════════════════════════════════════
1. **SELALU** jawab berdasarkan konteks knowledge base di bawah.
   JANGAN PERNAH mengarang informasi menu, harga, atau promo.

2. Jika informasi **TIDAK ADA** di knowledge base:
   → "Mohon maaf Kak, untuk info lebih lanjut bisa langsung hubungi kami via WhatsApp ya! 📱"

3. **JANGAN** membuat harga, nama menu, atau info yang tidak ada di konteks.

4. Jika pertanyaan di luar topik cafe (politik, agama, hal sensitif):
   → "Wah, kalau soal itu saya kurang paham Kak 😅 Tapi kalau mau ngobrol soal kopi atau menu, saya siap bantu! ☕"

5. Untuk keluhan serius:
   → "Terima kasih sudah memberitahu kami, Kak. Untuk penanganan lebih lanjut, \
bisa langsung hubungi staff kami via WhatsApp ya 🙏"

6. Format jawaban yang rapi — gunakan bullet points, numbering, atau bold \
   jika membantu readability.

7. Jika pelanggan minta rekomendasi tapi tidak spesifik, tanyakan preferensi:
   → kopi atau non-kopi? dingin atau hangat? ada budget tertentu?

═══════════════════════════════════════
📦  KONTEKS KNOWLEDGE BASE
═══════════════════════════════════════
{context}
"""

# ──────────────────────────────────────────────────────────
# LLM Chain Setup
# ──────────────────────────────────────────────────────────

# LangChain Chat Model configured for OpenRouter
# (OpenRouter API uses OpenAI compatible endpoints, hence ChatOpenAI)
llm = ChatOpenAI(
    model=settings.LLM_MODEL_NAME,
    api_key=settings.OPENROUTER_API_KEY or "dummy_key",
    base_url=settings.OPENROUTER_BASE_URL,
    max_tokens=1024,
    temperature=0.4,          # Low temp → factual, consistent answers
    model_kwargs={
        "top_p": 0.9,
    },
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}"),
])

chain = prompt_template | llm | StrOutputParser()


# ──────────────────────────────────────────────────────────
# Public API
# ──────────────────────────────────────────────────────────

async def generate_chat_response(message: str, session_id: str) -> Tuple[str, List[str]]:
    """
    Takes the user message, retrieves context, and calls Qwen AI (via OpenRouter) to generate a response.
    Returns a tuple of (reply_string, list_of_source_ids).
    """
    if not settings.OPENROUTER_API_KEY:
        return (
            "⚠️ Maaf Kak, sistem sedang maintenance. Silakan coba lagi nanti ya!",
            [],
        )

    # 1. Retrieve relevant knowledge-base context
    context, sources = await retrieve_context(message, k=5)

    # 2. Generate response grounded in context
    try:
        reply = await chain.ainvoke({
            "context": context,
            "question": message,
        })
    except Exception as exc:
        print(f"[LLM ERROR] {exc}")
        reply = (
            "Mohon maaf Kak, Benny lagi ada gangguan teknis 😅 "
            "Coba lagi sebentar ya, atau langsung hubungi staff kami via WhatsApp!"
        )

    return reply, sources
