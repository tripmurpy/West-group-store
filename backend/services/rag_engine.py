from core.config import settings
from supabase import create_client, Client
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
import base64
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# Initialize Supabase Client
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)

# Initialize Qwen Embeddings via OpenRouter / OpenAI API compatibility
embeddings = OpenAIEmbeddings(
    model=settings.EMBEDDING_MODEL_NAME,
    api_key=settings.OPENROUTER_API_KEY,
    base_url=settings.OPENROUTER_BASE_URL,
    # dimensions parameter is only available in recent versions of langchain-openai,
    # but Qwen embeddings usually default to their model's output dims.
    # Qwen v1/v2 defaults to 1536 which matches our DB schema.
)

# Initialize Supabase Vector Store
vector_store = SupabaseVectorStore(
    client=supabase,
    embedding=embeddings,
    table_name="documents",
    query_name="match_documents"
)

async def process_document(file_content: bytes, filename: str) -> int:
    """
    Parses a document, chunks it, and uploads to Supabase pgvector.
    """
    print(f"Processing document {filename}...")
    
    filename_lower = filename.lower()
    if filename_lower.endswith(('.png', '.jpg', '.jpeg')):
        # Encode image to base64
        base64_image = base64.b64encode(file_content).decode('utf-8')
        img_type = "jpeg" if filename_lower.endswith(('jpg', 'jpeg')) else "png"
        image_url = f"data:image/{img_type};base64,{base64_image}"
        
        # Call Vision LLM via OpenRouter
        vision_llm = ChatOpenAI(
            model=settings.VISION_MODEL_NAME,
            api_key=settings.OPENROUTER_API_KEY or "dummy_key",
            base_url=settings.OPENROUTER_BASE_URL,
            max_tokens=2000
        )
        
        message = HumanMessage(
            content=[
                {"type": "text", "text": "Extract all text from this image accurately. Reply ONLY with the extracted text. Do not add any conversational text."},
                {"type": "image_url", "image_url": {"url": image_url}}
            ]
        )
        
        try:
            print("Extracting text from image using Vision LLM...")
            response = await vision_llm.ainvoke([message])
            text_content = response.content
            print(f"Extracted {len(text_content)} characters from image.")
        except Exception as e:
            print(f"Error extracting text from image: {e}")
            return 0
    else:
        # Very basic text decoding for example purposes
        text_content = file_content.decode('utf-8', errors='ignore')
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""]
    )
    
    texts = text_splitter.split_text(text_content)
    
    documents = [
        Document(
            page_content=text,
            metadata={"source": filename, "chunk": i}
        ) for i, text in enumerate(texts)
    ]
    
    # Add to Supabase
    if documents:
        vector_store.add_documents(documents)
    
    return len(documents)

async def retrieve_context(query: str, k: int = 3) -> tuple[str, list[str]]:
    """
    Searches the vector database for relevant chunks based on the query.
    Returns concatenated text context and a list of sources.
    """
    try:
        query_embedding = embeddings.embed_query(query)
        response = supabase.rpc(
            "match_documents",
            {
                "query_embedding": query_embedding,
                "match_count": k,
                "filter": {}
            }
        ).execute()
        
        context_parts = []
        sources = []
        if response.data:
            for item in response.data:
                source = item.get("metadata", {}).get("source", "unknown")
                context_parts.append(f"[Source: {source}]\n{item.get('content', '')}")
                sources.append(source)
        
        if not context_parts:
            return "No relevant context found in the knowledge base.", []
        return "\n\n---\n\n".join(context_parts), list(set(sources))
    except Exception as e:
        print(f"Error retrieving context: {e}")
        return "", []
