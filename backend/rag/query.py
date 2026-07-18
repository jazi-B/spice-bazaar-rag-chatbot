import os
import logging
from typing import List, Dict, Any, Tuple
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from backend.config import settings
from backend.ingestion.ingest import get_vector_store

logger = logging.getLogger(__name__)

def retrieve_relevant_documents(question: str, k: int = 4) -> List[Tuple[Document, float]]:
    """Queries ChromaDB and returns top matching documents with L2 distance scores."""
    try:
        vector_store = get_vector_store()
        results = vector_store.similarity_search_with_score(question, k=k)
        return results
    except Exception as e:
        logger.exception("Failed to retrieve documents from Chroma vector store.")
        return []

def query_restaurant_bot(question: str) -> Dict[str, Any]:
    """Retrieves relevant context chunks and prompts Google Gemini for a constrained response.
    
    Constraint rules:
    - Answer ONLY using retrieved context.
    - If context is insufficient, reply exactly with:
      "I couldn't find this information in the restaurant knowledge base."
    """
    # 1. Retrieve context chunks with scores
    results = retrieve_relevant_documents(question, k=10)
    
    # 2. Log retrieval scores for auditing/debugging
    logger.info(f"--- RAG RETRIEVAL FOR QUESTION: '{question}' ---")
    retrieved_chunks = []
    context_parts = []
    
    for idx, (doc, score) in enumerate(results):
        source = os.path.basename(doc.metadata.get("source", "Unknown"))
        logger.info(f"Chunk #{idx+1} | Source: {source} | L2 Distance Score: {score:.4f}")
        
        retrieved_chunks.append({
            "chunk_index": idx + 1,
            "source": source,
            "score": float(score),
            "content": doc.page_content
        })
        
        context_parts.append(doc.page_content)
        
    context_text = "\n\n---\n\n".join(context_parts)
    
    # 3. Check for API keys and initialize LLM client (Groq if key is present, fallback to Gemini)
    groq_key = settings.GROQ_API_KEY or os.environ.get("GROQ_API_KEY")
    if groq_key:
        from langchain_groq import ChatGroq
        llm = ChatGroq(
            model=settings.LLM_MODEL,
            temperature=0.0,
            groq_api_key=groq_key
        )
        logger.info(f"Using Groq LLM: {settings.LLM_MODEL}")
    else:
        gemini_key = settings.GOOGLE_API_KEY or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
        if not gemini_key:
            logger.error("No API keys found for either Groq or Google Gemini.")
            return {
                "status": "error",
                "answer": "System configuration error: Both GOOGLE_API_KEY and GROQ_API_KEY are missing.",
                "retrieved_chunks": []
            }
        fallback_model = "gemini-2.5-flash" if "gemini" not in settings.LLM_MODEL.lower() else settings.LLM_MODEL
        llm = ChatGoogleGenerativeAI(
            model=fallback_model,
            temperature=0.0,
            google_api_key=gemini_key
        )
        logger.info(f"Using Google Gemini LLM fallback: {fallback_model}")
    
    # 5. Build restaurant assistant system prompt with logical reasoning allowed
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a professional restaurant assistant for Spice Bazaar.\n"
            "Answer the question using ONLY the provided retrieved context.\n"
            "You are allowed and encouraged to perform basic logical reasoning, comparisons, and mathematical calculations (such as comparing capacities or menu items) based on the figures and facts in the context.\n"
            "Do NOT make up information or assume facts not supported by the context.\n"
            "If the information is completely missing or cannot be logically deduced from the context, politely say:\n"
            "\"I couldn't find this information in the restaurant knowledge base.\"\n\n"
            "Retrieved Context:\n"
            "{context}"
        )),
        ("human", "{question}")
    ])
    
    chain = prompt | llm | StrOutputParser()
    
    try:
        response = chain.invoke({
            "context": context_text if context_text else "No relevant context found.",
            "question": question
        })
        answer = response.strip()
        logger.info(f"Gemini response: '{answer}'")
        
        return {
            "status": "success",
            "answer": answer,
            "retrieved_chunks": retrieved_chunks
        }
    except Exception as e:
        logger.exception("Error calling Gemini model.")
        return {
            "status": "error",
            "answer": f"Error generating answer: {e}",
            "retrieved_chunks": retrieved_chunks
        }
