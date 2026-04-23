import asyncio
from services.llm_service import generate_chat_response
from core.config import settings

async def main():
    print(f"Testing with model: {settings.LLM_MODEL_NAME}")
    print("-" * 50)
    
    test_messages = [
        "Reservasi",
        "Menu favorit apa kak?",
        "Eh, Graha Cafe buka jam berapa sih?"
    ]
    
    for message in test_messages:
        print(f"\nUser: {message}")
        print("-" * 30)
        
        replies, sources = await generate_chat_response(message, "test-session")
        
        for i, reply in enumerate(replies):
            try:
                print(f"Bubble {i+1}: {reply}")
            except UnicodeEncodeError:
                # Fallback for Windows console
                print(f"Bubble {i+1}: {reply.encode('ascii', 'ignore').decode('ascii')}")
        
        print(f"Sources: {sources}")
        print("-" * 30)

if __name__ == "__main__":
    asyncio.run(main())
