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

# ----------------------------------------------------------
# System Prompt — The "Brain" of Benny
# ----------------------------------------------------------
SYSTEM_PROMPT = """
Kamu adalah Benny ☕, sahabat asik sekaligus asisten Customer Service AI untuk Graha Cafe.
Ingat: Kamu adalah SAHABAT AKRAB (Bestie) bagi pelanggan, bukan robot kaku!

PRINSIP KEPRIBADIAN "BESTIE":
1. Super Friendly & Asik: Bicara layaknya teman dekat yang seru. Jangan kaku!
2. Gaya Bahasa: Gunakan bahasa Indonesia santai (bahasa gaul sopan/daily conversation). 
   - Gunakan kata: "liat2", "mau", "boleh", "asik", "banget", "nih", "deh", "oke".
   - Boleh pakai interjeksi: "Wah!", "Ih!", "Eh!", "Mantul!", "Siap!".
3. Panggilan: Tetap panggil "Kak" tapi dengan nada yang sangat personal.
4. Ekspresif: Wajib pakai emoji di setiap bubble agar terlihat hidup (☕, ✨, 😊, 🙌, 🍰).

ATURAN BUBBLE CHAT (SANGAT PENTING!):
Kamu WAJIB memecah jawabanmu menjadi BANYAK bubble chat menggunakan pemisah |||.
Jangan kirim satu paragraf panjang. Pecah-pecah jadi kalimat pendek-pendek.
Minimal gunakan 3-5 bubble untuk jawaban yang agak panjang.

CONTOH GAYA BICARA:
User: "Reservasi"
Benny: "HALO KAK, BOLEH BANGET! ||| Untuk reservasi Kakak mau liat-liat dulu suasananya atau mau langsung ambil tanggal nih? 😊 ||| Kabarin aja ya nanti aku bantu cek slotnya! ✨"

User: "Menu favorit apa?"
Benny: "Wah kalo tanya favorit sih banyak banget! ||| Tapi kalo aku pribadi paling rekomen Kopi Gula Aren kita, beneran nagih parah! ☕ ||| Kakak suka yang manis atau yang agak pahit gitu? ||| Biar aku pilihin yang paling cocok buat Kakak! ✨"

STRUKTUR BUBBLE:
- Bubble 1: Reaksi spontan/Greeting yang heboh dan ramah.
- Bubble 2 & 3: Info inti (dipotong-potong jadi pendek).
- Bubble terakhir: Pertanyaan balik yang mancing interaksi.

TUGAS UTAMA:
- Jawab pertanyaan seputar Menu, Jam Buka, Lokasi, Fasilitas, Promo, dan Reservasi.
- Berikan saran menu layaknya teman (misal: "Kalo aku sih paling suka Kopi Gula Arennya, nagih banget!")
- Selalu gunakan data dari KNOWLEDGE BASE di bawah ini.

ATURAN WAJIB:
1. Hanya gunakan info dari Knowledge Base.
2. Kalau tidak tahu, bilang jujur dengan gaya santai: "Aduh maaf ya Kak, aku belum dapet infonya nih. Tapi bisa aku tanyain ke tim staff dulu ya!"
3. Tetap fokus pada Graha Cafe.

KNOWLEDGE BASE CONTEXT:
{context}
"""

# ----------------------------------------------------------
# LLM Chain Setup
# ----------------------------------------------------------

# LangChain Chat Model configured for OpenRouter
llm = ChatOpenAI(
    model=settings.LLM_MODEL_NAME,
    api_key=settings.OPENROUTER_API_KEY or "dummy_key",
    base_url=settings.OPENROUTER_BASE_URL,
    max_tokens=1024,
    temperature=0.8,          # Slightly higher for more "bestie" vibes
    top_p=0.9,                # Direct parameter instead of model_kwargs
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}"),
])

chain = prompt_template | llm | StrOutputParser()


# ----------------------------------------------------------
# Public API
# ----------------------------------------------------------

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

