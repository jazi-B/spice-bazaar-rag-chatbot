# 🍽️ Spice Bazaar RAG Chatbot

An end-to-end, production-ready **Retrieval-Augmented Generation (RAG)** Chatbot designed to assist customers of **Spice Bazaar** (and configurable for other restaurants, e.g., 14th Street Pizza). The application features a modular **FastAPI** backend orchestrating a LangChain pipeline with **Chroma DB**, **Groq**, and **Google Gemini** embeddings, paired with a modern, responsive **React + Vite** frontend styled using **Tailwind CSS v4**.

---

## 🌟 Key Features

### 🧠 Advanced RAG Backend
- **FastAPI API**: High-performance asynchronous endpoints for querying (`/chat`), system checks (`/health`), and custom document ingestions (`/ingest`).
- **LangChain RAG Pipeline**: Combines retrieval of relevant menu/restaurant context with a state-of-the-art LLM for precise, factual answers.
- **Smart Ingestion Pipeline**: Auto-detects changes in knowledge-base documents using MD5 hashing, avoiding redundant processing and API calls.
- **Chroma DB Vector Store**: Local vector store utilizing Google Gemini Embeddings (`models/gemini-embedding-001`) for semantic search.
- **Groq Llama-3 Inference**: Employs `llama-3.1-8b-instant` through Groq for fast, cost-efficient, and accurate conversational responses.

### 🎨 Modern & Responsive Frontend
- **Interactive Chat Interface**: Sleek, message-based chat UI with bubble formatting for users and the bot.
- **Source Attribution**: Displays the exact text chunks and source metadata retrieved from the vector store for complete transparency.
- **Live Health Monitor**: Real-time checking of the backend status, database document count, knowledge files, and API key configurations.
- **Manual Ingestion Panel**: Trigger data ingestion directly from the UI with real-time feedback.
- **Lucide React Icons & Tailwind v4**: Modern, premium design with micro-animations and clean visual styling.

---

## 🏗️ Architecture

```mermaid
graph TD
    User([User Client]) <--> Frontend[React + Vite / Tailwind v4]
    Frontend <--> FastAPI[FastAPI Backend]
    
    subgraph RAG Pipeline
        FastAPI --> QueryEngine[Query Engine]
        QueryEngine --> GoogleEmbed[Gemini Embeddings]
        GoogleEmbed --> Chroma[Chroma DB Vector Store]
        Chroma --> Context[Context Retrieval]
        Context --> GroqLLM[Groq LLM: Llama-3.1-8b]
        GroqLLM --> ChatResponse[Formulated Response]
        ChatResponse --> FastAPI
    end
    
    subgraph Ingest Pipeline
        FastAPI --> Ingest[Ingest Pipeline]
        Ingest --> Docs[restaurant.pdf / restaurant.txt]
        Docs --> HashCheck{Hash Changed?}
        HashCheck -- Yes --> TextSplit[Recursive Text Splitter]
        TextSplit --> ChromaGen[Generate & Store Embeddings]
        HashCheck -- No --> Skip[Skip Ingestion]
    end
```

---

## ⚙️ Tech Stack

- **Backend**: Python 3.10+, FastAPI, Uvicorn, Pydantic, python-dotenv
- **Orchestration / RAG**: LangChain, LangChain Community, LangChain Google GenAI, LangChain Groq
- **Vector Database**: Chroma DB (`langchain-chroma`)
- **Frontend**: React (v19), Vite, Tailwind CSS v4, Lucide React

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- Node.js (v18+) & npm
- [Groq API Key](https://console.groq.com/)
- [Google Gemini API Key](https://aistudio.google.com/)

---

### 1. Backend Setup

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   Create a `.env` file in the `backend/` directory by copying `.env.example`:
   ```bash
   cp .env.example .env
   ```
   Open the `.env` file and fill in your API keys:
   ```env
   GOOGLE_API_KEY=your_gemini_api_key_here
   GROQ_API_KEY=your_groq_api_key_here
   ```

5. **Start the FastAPI server**:
   ```bash
   python main.py
   ```
   The backend will run at `http://127.0.0.1:8000`. You can view the interactive Swagger API documentation at `http://127.0.0.1:8000/docs`.

---

### 2. Frontend Setup

1. **Navigate to the frontend directory**:
   ```bash
   cd ../frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the Vite dev server**:
   ```bash
   npm run dev
   ```
   The frontend will run at `http://localhost:5173`. Open this URL in your browser to interact with the chatbot!

---

## 📂 Project Structure

```text
├── backend/
│   ├── data/                 # Raw documents, vector store, and ingest hashes
│   │   ├── restaurant.txt    # Ingestion source document
│   │   └── chroma_db/        # Chroma DB persistent database directory
│   ├── ingestion/
│   │   └── ingest.py         # Text loading, splitting, and vector store upload
│   ├── rag/
│   │   └── query.py          # Retriever setup, LLM query logic, and prompts
│   ├── config.py             # Settings management with Pydantic BaseSettings
│   ├── main.py               # FastAPI application definition and endpoints
│   ├── requirements.txt      # Python backend dependencies
│   └── .env                  # Local secrets configuration (Ignored in Git)
│
├── frontend/
│   ├── public/               # Static assets
│   ├── src/
│   │   ├── App.jsx           # Main React chatbot component
│   │   ├── App.css           # Custom styles
│   │   └── main.jsx          # Vite React entry point
│   ├── package.json          # Frontend packages and scripts
│   ├── vite.config.js        # Vite configurations
│   └── .gitignore            # Frontend-specific ignore rules
│
└── .gitignore                # Root gitignore rules
```

---

## 🔒 Security Note
Never commit the backend `.env` file to your version control. The root `.gitignore` is pre-configured to ignore all local secrets files to prevent credential leakage. An `.env.example` file is provided for reference.
