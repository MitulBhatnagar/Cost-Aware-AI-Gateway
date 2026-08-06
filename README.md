# Cost-Aware AI Gateway

A multimodal AI middleware pipeline designed to drastically reduce enterprise API costs (OpenAI, Anthropic) through dynamic semantic routing, edge inference, and secure Python sandboxing.

Instead of sending every user request to an expensive cloud LLM, this gateway intercepts the payload, calculates its complexity using a localized neural network, and dynamically routes it. Simple text, vision processing, and structured data analysis are executed entirely on edge hardware, while high-complexity reasoning is routed to the cloud.

---

## Core Architecture & Features

### 1. Semantic Router (Vector Embeddings)
Keyword matching is brittle. This pipeline utilizes `all-MiniLM-L6-v2` (Sentence-Transformers) to convert incoming prompts into 384-dimensional mathematical vectors. It calculates the Cosine Similarity against baseline task vectors to intelligently route tasks between local hardware and premium APIs.

### 2. Autonomous Data Agent (Python Sandbox)
LLMs hallucinate mathematical data. This gateway features a restricted local execution environment. When users upload structured data (e.g., CSVs of cricket match data or financial tables), the model is prompted to generate `pandas` scripts. The gateway executes this code safely using an isolated `local_env` dictionary and streams the true mathematical output back to the client.

### 3. Edge Vision Engine
Evades cloud vision API costs by processing images directly in local VRAM. It utilizes `Moondream2` (1.8B parameters) compressed via 4-bit NormalFloat (NF4) quantization (`bitsandbytes`) to ensure stable inference on constrained hardware without Out-Of-Memory (OOM) crashes.

### 4. Real-Time SSE Streaming
Features a decoupled frontend/backend architecture. The FastAPI backend utilizes Asynchronous Generators to yield tokens via Server-Sent Events (SSE). The Streamlit frontend intercepts this byte-stream to render text character-by-character, drastically reducing perceived latency.

---

## Technology Stack

* **Frontend UI:** Streamlit
* **API Backend:** FastAPI, Uvicorn
* **Data Streaming:** SSE-Starlette, Requests
* **Machine Learning & NLP:** PyTorch, Transformers, Hugging Face
* **Vector Mathematics:** Scikit-Learn, Sentence-Transformers
* **Data Execution Engine:** Pandas

---

## Future Roadmap: RAG Integration
The next evolution of this pipeline will implement Retrieval-Augmented Generation (RAG). 
By repurposing the existing `all-MiniLM-L6-v2` embedding model, the gateway will vectorize uploaded multi-module syllabi and engineering design PDFs, storing them in a local FAISS vector database. This will allow the gateway to inject hyper-specific, private document context into the LLM prompt context window, creating a fully localized, privacy-first research assistant.

---

## Local Installation & Execution

**1. Clone the repository and install dependencies:**
```bash
git clone [https://github.com/YOUR_USERNAME/Cost-Aware-AI-Gateway.git](https://github.com/YOUR_USERNAME/Cost-Aware-AI-Gateway.git)
cd Cost-Aware-AI-Gateway
pip install -r requirements.txt