import os
import sys
from dotenv import load_dotenv

# Ensure root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.config import settings

# Load .env file
load_dotenv()

def run_diagnostics():
    # Load API Key
    api_key = settings.GOOGLE_API_KEY or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: No API Key found in backend/.env or environment variables.")
        return

    print("="*60)
    print("GEMINI API KEY DIAGNOSTIC UTILITY")
    print("="*60)
    print(f"Key prefix: '{api_key[:8]}...'" if api_key else "Key: None")
    
    # Try importing google-genai
    try:
        from google import genai
    except ImportError:
        print("ERROR: google-genai package is not installed. Please run `pip install google-genai`")
        return
        
    try:
        print("\nConnecting to Gemini API using google-genai client...")
        client = genai.Client(api_key=api_key)
        
        print("\nListing all models accessible to this API key:")
        print("-" * 50)
        
        models = list(client.models.list())
        if not models:
            print("No models returned by list().")
        else:
            for model in models:
                supported = ", ".join(model.supported_actions) if hasattr(model, "supported_actions") else "unknown"
                print(f"- {model.name} (Supported: {supported})")
                
    except Exception as e:
        print("\nAPI Call Failed!")
        print(f"Error Message: {e}")
        print("\nCommon Causes:")
        print("1. The API key is invalid or expired.")
        print("2. The 'Generative Language API' service is not enabled for this API key's project in Google Cloud Console.")
        print("3. Your current IP/region is not supported for Google AI Studio.")
        print("4. Standard developer API keys should start with 'AIzaSy'. If your key starts with 'AQ.', verify if it is a Vertex AI key.")
    print("="*60)

if __name__ == "__main__":
    run_diagnostics()
