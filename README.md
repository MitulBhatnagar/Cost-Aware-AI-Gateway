# Cost-Aware Edge-Cloud AI Gateway (V2 Multimodal)

## Executive Summary
An enterprise-grade multimodal AI routing middleware engineered to optimize compute expenditure by dynamically delegating text and vision workloads between local edge hardware and cloud-based models. The system acts as a semantic load balancer, intercepting incoming prompts, mapping them into a 384-dimensional vector space, and calculating computational intent. High-complexity reasoning is routed to premium cloud APIs, while formatting, text generation, and local vision processing are offloaded to locally hosted, quantized edge models—achieving 100% cost evasion on offloaded workloads.

## Technical Architecture
* **Backend Framework:** FastAPI (Python 3.12, Uvicorn, REST & Base64 Image Processing)
* **Frontend Telemetry:** Streamlit with Custom CSS (Space Grotesk / Inter)
* **Semantic Router:** `all-MiniLM-L6-v2` (Sentence Transformers, Scikit-Learn)
* **Edge Text Engine:** `unsloth/Llama-3.2-1B-Instruct` (BitsAndBytes NF4 Quantization)
* **Edge Vision Engine:** `vikhyatk/moondream2` (1.8B Parameter VQA Model)
* **Hardware Target:** Optimized for strict <4GB VRAM environments (NVIDIA GTX 1650)

## Quantitative Impact & Core Systems

### 1. Multimodal Vision Processing
Integrated a localized 1.8-billion parameter vision-language model to process image inputs directly on edge hardware. Incoming images are encoded via Base64, passed to the FastAPI backend, and processed in VRAM to extract spatial, focal, and contextual data without triggering expensive cloud vision API costs.

### 2. Vector-Based Semantic Routing
Eliminates brittle keyword-matching by utilizing a localized embedding model executing purely on the CPU. Incoming text is vectorized and measured via cosine similarity against baseline task clusters, adding negligible latency to the request pipeline while drastically improving routing accuracy.

### 3. Extreme VRAM Optimization
Successfully deployed both a 1-billion parameter language model and a 1.8-billion parameter vision model onto a constrained 4GB VRAM GPU. By implementing 4-bit NormalFloat (NF4) quantization and configuring strict PyTorch device maps, the system maintains stable edge inference without Out-Of-Memory (OOM) failures.

### 4. Automated Cost Evasion & Telemetry
The gateway includes a high-contrast observability dashboard tracking system telemetry in real time. It monitors total edge offloads versus cloud invocations and calculates exact USD savings per localized request based on standard commercial API token pricing.
