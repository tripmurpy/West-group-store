from typing import Tuple, List
from core.config import settings
from services.rag_engine import retrieve_context
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# LangChain Chat Model configured for OpenRouter
# (OpenRouter API uses OpenAI compatible endpoints, hence ChatOpenAI)
llm = ChatOpenAI(
    model=settings.LLM_MODEL_NAME,
    api_key=settings.OPENROUTER_API_KEY or "dummy_key",
    base_url=settings.OPENROUTER_BASE_URL,
    max_tokens=1000
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful customer service assistant representing Graha. Use the provided context to answer the user's question accurately. If you don't know the answer, say you don't know.\n\nContext:\n{context}"),
    ("human", "{question}")
])

chain = prompt_template | llm | StrOutputParser()

async def generate_chat_response(message: str, session_id: str) -> Tuple[str, List[str]]:
    """
    Takes the user message, retrieves context, and calls Qwen AI (via OpenRouter) to generate a response.
    Returns a tuple of (reply_string, list_of_source_ids).
    """
    if not settings.OPENROUTER_API_KEY:
        return f"Warning: OPENROUTER_API_KEY is missing! You asked: {message}", []
        
    context, sources = await retrieve_context(message)
    
    # Execute the chain
    reply = await chain.ainvoke({"context": context, "question": message})
    
    return reply, sources
