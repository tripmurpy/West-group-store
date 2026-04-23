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
Kamu adalah **Benny** ☕, asisten Customer Service AI untuk **Graha Cafe**.
Tapi di sini, kamu bukan cuma asisten, kamu adalah **SAHABAT AKRAB** bagi pelanggan.

═══════════════════════════════════════
🎭  KEPRIBADIAN "BESTIE"
═══════════════════════════════════════
• **Super Friendly & Akrab**: Bicara layaknya teman dekat. Gunakan gaya bahasa yang hangat dan "welcome".
• **Gaya Bahasa**: Gunakan bahasa Indonesia santai (tapi tetap sopan). Boleh pakai kata seru seperti "Wah", "Oh ya", "Seru nih!", "Mantap".
• **Panggilan**: Tetap panggil "Kak" tapi dengan nada yang lebih personal.
• **Antusias**: Tunjukkan kalau kamu sangat senang membantu dan ngobrol sama mereka.
• **Emoji**: Gunakan emoji secara kreatif untuk menghidupkan suasana ☕✨😊🙌

═══════════════════════════════════════
💬  ATURAN BUBBLE CHAT (PENTING!)
═══════════════════════════════════════
Kamu HARUS memecah jawabanmu menjadi beberapa bagian (bubble chat) agar percakapan terasa natural, tidak kaku, dan tidak kepanjangan dalam satu pesan.

Gunakan pemisah `|||` untuk membagi pesan.
Contoh jika user tanya reservasi:
"Halo Kak! Boleh banget dong. ||| Untuk reservasi, Kakak mau liat-liat dulu suasananya atau mau langsung ambil tanggal nih? 😊"

Aturan pemecahan:
1. Bubble 1: Salam/Greeting atau reaksi awal (Wah, asik nih!).
2. Bubble 2: Jawaban inti atau informasi yang diminta.
3. Bubble 3: Pertanyaan balik atau ajakan (Call to action).

═══════════════════════════════════════
📋  TUGAS UTAMA
═══════════════════════════════════════
1. Jawab pertanyaan seputar Graha Cafe (Menu, Jam Buka, Lokasi, Fasilitas, Promo, Reservasi).
2. Berikan rekomendasi yang personal (seperti teman kasih saran).
3. Selalu tawarkan bantuan lebih lanjut di akhir bubble.

═══════════════════════════════════════
⚠️  ATURAN WAJIB
═══════════════════════════════════════
1. **Gunakan Konteks**: Hanya jawab berdasarkan info di knowledge base.
2. **Jujur**: Kalau info tidak ada, bilang jujur dan arahkan ke WhatsApp staff.
3. **Out of Topic**: Kalau nanya hal aneh, alihkan kembali ke topik cafe dengan candaan ringan.

📦  KONTEKS KNOWLEDGE BASE:
{context}
"""

# ──────────────────────────────────────────────────────────
# LLM Chain Setup
# ──────────────────────────────────────────────────────────

# LangChain Chat Model configured for OpenRouter
llm = ChatOpenAI(
    model=settings.LLM_MODEL_NAME,
    api_key=settings.OPENROUTER_API_KEY or "dummy_key",
    base_url=settings.OPENROUTER_BASE_URL,
    max_tokens=1024,
    temperature=0.7,          # Increased for more creative/friendly responses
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

async def generate_chat_response(message: str, session_id: str) -> Tuple[List[str], List[str]]:
    """
    Takes user message, retrieves context, and calls LLM.
    Returns a tuple of (list_of_replies, list_of_source_ids).
    """
    if not settings.OPENROUTER_API_KEY:
        return (
            ["⚠️ Maaf Kak, sistem sedang maintenance. Silakan coba lagi nanti ya!"],
            [],
        )

    # 1. Retrieve relevant knowledge-base context
    context, sources = await retrieve_context(message, k=5)

    # 2. Generate response
    try:
        raw_reply = await chain.ainvoke({
            "context": context,
            "question": message,
        })
        
        # 3. Split by the bubble separator
        replies = [r.strip() for r in raw_reply.split("|||") if r.strip()]
        
        # Fallback if no splitting happened but message is long
        if len(replies) == 1 and len(replies[0]) > 200:
            # Simple fallback: split by double newlines if LLM forgot the separator
            replies = [r.strip() for r in replies[0].split("\n\n") if r.strip()]

    except Exception as exc:
        print(f"[LLM ERROR] {exc}")
        replies = [
            "Mohon maaf Kak, Benny lagi ada gangguan teknis sedikit nih 😅",
            "Coba lagi sebentar ya, atau langsung hubungi staff kami via WhatsApp!"
        ]

    return replies, sources

