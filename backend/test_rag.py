import os
import sys
import logging

# Ensure root folder is in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.ingestion.ingest import run_ingestion_pipeline
from backend.rag.query import query_restaurant_bot

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

TEST_QUESTIONS = [
    "What is Spice Bazaar?",
    "Do you offer outdoor seating?",
    "Do you have a private dining area?",
    "What is your refund policy?",
    "Do you serve pizza?"  # Out of KB question (should return fallback)
]

def run_tests():
    print("\n" + "="*60)
    print("SPICE BAZAAR - RAG VERIFICATION RUNNER")
    print("="*60)
    
    # 1. Run Ingestion
    print("\n--- STEP 1: Running Ingestion Pipeline ---")
    res = run_ingestion_pipeline(force=True)
    print(f"Status: {res['status']}")
    print(f"Message: {res['message']}")
    
    if res["status"] == "error":
        print("Aborting test due to ingestion error.")
        return

    # 2. Query each question and display the retrieval logs and answers
    print("\n--- STEP 2: Running Evaluation Questions ---")
    for idx, q in enumerate(TEST_QUESTIONS, 1):
        print(f"\nQuestion #{idx}: '{q}'")
        print("-" * (len(q) + 15))
        
        result = query_restaurant_bot(q)
        print(f"RESPONSE:\n{result['answer']}\n")
        
        print("RETRIEVED CHUNKS:")
        for chunk in result["retrieved_chunks"]:
            print(f"  - Source: {chunk['source']} | L2 Distance Score: {chunk['score']:.4f}")
            print(f"    Content: {chunk['content'][:110]}...")
        print("="*60)

if __name__ == "__main__":
    run_tests()
