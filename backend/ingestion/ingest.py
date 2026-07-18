import os
import hashlib
import logging
from typing import Dict, Any, List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader

from backend.config import settings

logger = logging.getLogger(__name__)

def calculate_file_hash(file_path: str) -> str:
    """Computes the MD5 hash of a file to detect changes and avoid redundant embeddings."""
    if not os.path.exists(file_path):
        return ""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def get_embeddings_client():
    """Initializes and returns the Google GenAI Embeddings client."""
    api_key = settings.GOOGLE_API_KEY or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    key_to_pass = api_key if api_key else None
    
    if not key_to_pass:
        logger.warning("No Google API Key found in settings or environment variables.")
        
    return GoogleGenerativeAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        google_api_key=key_to_pass
    )

def get_vector_store() -> Chroma:
    """Retrieves the persistent Chroma vector store instance."""
    embeddings = get_embeddings_client()
    return Chroma(
        persist_directory=settings.CHROMA_DB_DIR,
        embedding_function=embeddings
    )

def run_ingestion_pipeline(force: bool = False) -> Dict[str, Any]:
    """Indexes the restaurant knowledge base (PDF or TXT) into ChromaDB.
    
    Workflow:
    1. Checks if restaurant.pdf exists (priority), then falls back to restaurant.txt.
    2. Calculates the MD5 checksum of the active file and compares with ingest_hash.txt.
    3. If hash matches and force=False, skips ingestion to conserve API quota.
    4. Loads pages using PyPDFLoader for PDF, or standard reader for TXT.
    5. Splits pages into semantic chunks (size 1000, overlap 200).
    6. Overwrites the Chroma vector store index.
    7. Saves the new MD5 checksum.
    """
    pdf_path = settings.RESTAURANT_PDF_PATH
    txt_path = settings.RESTAURANT_TXT_PATH
    hash_path = settings.INGEST_HASH_PATH
    
    # Determine which file to ingest (priority: PDF)
    active_path = None
    if os.path.exists(pdf_path):
        active_path = pdf_path
        file_type = "pdf"
    elif os.path.exists(txt_path):
        active_path = txt_path
        file_type = "txt"
    else:
        logger.error(f"No source content file found. Checked: {pdf_path} and {txt_path}")
        return {
            "status": "error",
            "message": "Knowledge base files (restaurant.pdf or restaurant.txt) not found. Please place them in the data/ directory."
        }
        
    # Calculate checksum of the active source file
    current_hash = calculate_file_hash(active_path)
    
    # Check if hash file exists and matches
    if not force and os.path.exists(hash_path):
        try:
            with open(hash_path, 'r', encoding='utf-8') as h_f:
                saved_hash = h_f.read().strip()
            if current_hash == saved_hash:
                logger.info(f"Source file '{os.path.basename(active_path)}' has not changed. Skipping ingestion.")
                return {
                    "status": "skipped",
                    "message": "Ingestion skipped. Knowledge base is already up to date."
                }
        except Exception as e:
            logger.warning(f"Error reading ingestion hash file: {e}. Proceeding with ingestion.")

    logger.info(f"Loading document for indexing: {active_path} (Type: {file_type})")
    try:
        # Load documents based on file type
        loaded_docs: List[Document] = []
        if file_type == "pdf":
            loader = PyPDFLoader(active_path)
            loaded_docs = loader.load()
        else:
            with open(active_path, 'r', encoding='utf-8') as f:
                content = f.read()
            loaded_docs = [
                Document(
                    page_content=content,
                    metadata={"source": active_path, "type": "restaurant_kb"}
                )
            ]
            
        # Split document into chunks: size 1000, overlap 200
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            add_start_index=True
        )
        split_docs = text_splitter.split_documents(loaded_docs)
        logger.info(f"Split source files into {len(split_docs)} semantic chunks.")
        
        # Initialize Google Embeddings
        embeddings = get_embeddings_client()
        
        # Reset existing Chroma collection programmatically to prevent mixed data
        try:
            old_store = Chroma(
                persist_directory=settings.CHROMA_DB_DIR,
                embedding_function=embeddings
            )
            old_store.delete_collection()
            logger.info("Successfully cleared existing Chroma collection to prevent mixed records.")
        except Exception as e:
            logger.warning(f"Could not clear collection programmatically: {e}. Trying direct folder deletion.")
            if os.path.exists(settings.CHROMA_DB_DIR):
                import shutil
                try:
                    shutil.rmtree(settings.CHROMA_DB_DIR)
                    logger.info("Successfully cleared Chroma DB directory folder.")
                except Exception as rmtree_err:
                    logger.error(f"Failed to delete Chroma directory: {rmtree_err}")

        logger.info("Initializing and writing to Chroma Vector DB...")
        
        vector_store = Chroma.from_documents(
            documents=split_docs,
            embedding=embeddings,
            persist_directory=settings.CHROMA_DB_DIR
        )
        
        # Save new MD5 hash trace
        os.makedirs(os.path.dirname(hash_path), exist_ok=True)
        with open(hash_path, 'w', encoding='utf-8') as h_f:
            h_f.write(current_hash)
            
        logger.info("Ingestion completed successfully.")
        return {
            "status": "success",
            "file_used": os.path.basename(active_path),
            "chunks_count": len(split_docs),
            "message": f"Successfully ingested {len(split_docs)} chunks from {os.path.basename(active_path)}."
        }
    except Exception as e:
        logger.exception("Ingestion failed.")
        return {
            "status": "error",
            "message": f"Ingestion failed: {e}"
        }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    res = run_ingestion_pipeline(force=True)
    print(res)
