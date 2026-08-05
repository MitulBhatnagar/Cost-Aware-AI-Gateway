# ⚡ Cost-Aware AI Gateway & Edge Router

An intelligent, full-stack LLM routing middleware designed to drastically reduce enterprise AI API costs. 

This system intercepts user prompts, maps them into a multidimensional vector space to calculate semantic complexity, and dynamically routes low-level tasks to a local edge model while reserving high-complexity logic for cloud APIs. The UI is built using the Discord Design System for a high-contrast, gaming-native aesthetic.

## 🏗️ Architecture & Tech Stack
* **Backend:** FastAPI (Python 3.12)
* **Frontend:** Streamlit (Custom Discord-Themed CSS UI)
* **Semantic Router:** `all-MiniLM-L6-v2` (Cosine Similarity Vector Matching)
* **Edge Engine:** `unsloth/Llama-3.2-1B-Instruct` (Quantized via BitsAndBytes)
* **Hardware Profile:** Optimized for constrained VRAM environments (GTX 1650)

## 🚀 Key Features
1. **Semantic Routing:** Uses sentence transformers to route based on mathematical intent rather than brittle keyword matching.
2. **Cost Telemetry:** Live dashboard tracks real-time usage and estimates API dollars saved per edge-offload.
3. **Resilient Failover:** If the cloud API crashes or rate-limits, the gateway intercepts the error and generates a fallback response locally.
4. **Discord Design System:** Custom glassmorphism, raised indigo surfaces, and high-intent electric green badges.

## 🧪 Example Routing Behavior
* **Prompt:** *"Fix the grammar and typos in this text."*
  * **Result:** 🟩 Routed to Edge GPU (High semantic similarity to formatting/summarization tasks). Cost: $0.00.
* **Prompt:** *"Explain the mathematical proof for the Gram-Schmidt orthogonalization process."*
  * **Result:** 🟦 Routed to Cloud API (High semantic similarity to complex reasoning/logic).