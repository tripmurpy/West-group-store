import asyncio
from services.rag_engine import process_document, retrieve_context
from services.llm_service import generate_chat_response

async def main():
    print("1. Mengunggah dokumen sampel...")
    sample_text = b"Graha adalah rumah sakit premium yang berlokasi di Jakarta Barat. Rumah sakit ini memiliki spesialisasi dalam kardiologi dan ortopedi. Jam operasionalnya adalah 24/7."
    chunks = await process_document(sample_text, "graha_info.txt")
    print(f"   Berhasil mengindeks {chunks} chunk(s).\n")
    
    print("2. Menguji pencarian RAG (Retrieval)...")
    query = "Di mana lokasi Rumah Sakit Graha dan apa spesialisasinya?"
    context, sources = await retrieve_context(query)
    print(f"   Konteks yang ditemukan:\n{context}\n")
    print(f"   Sumber: {sources}\n")
    
    print("3. Menguji respons penuh dari LLM Qwen...")
    reply, chat_sources = await generate_chat_response(query, "test-session-1")
    print(f"   Jawaban Bot:\n{reply}\n")
    print(f"   Sumber: {chat_sources}\n")

if __name__ == "__main__":
    asyncio.run(main())
