# Cost-Aware Edge-Cloud AI Gateway

## Executive Summary
An enterprise-grade LLM routing middleware engineered to optimize API expenditure by dynamically delegating inference tasks between local edge hardware and cloud-based models. The system acts as a semantic load balancer, intercepting incoming prompts, mapping them into a 384-dimensional vector space, and calculating computational intent. High-complexity reasoning is routed to premium cloud APIs (e.g., OpenAI), while formatting, summarization, and lightweight generation tasks are offloaded to a locally hosted, 4-bit quantized model, achieving 100% cost evasion on offloaded workloads.

## Technical Architecture
* Backend Framework: FastAPI (Python 3.12, Uvicorn)
* Frontend Telemetry: Streamlit with Custom CSS (Space Grotesk / Inter)
* Semantic Router: `all-MiniLM-L6-v2` (Sentence Transformers, Scikit-Learn)
* Edge Inference Engine: `unsloth/Llama-3.2-1B-Instruct`
* Quantization: BitsAndBytes (NF4, Double Quantization, FP16 Compute)
* Hardware Target: Optimized for strict <4GB VRAM environments (NVIDIA GTX 1650)

## Quantitative Impact & Core Systems

### 1. Vector-Based Semantic Routing
Eliminates brittle keyword-matching or regex parsing by utilizing a localized embedding model executing purely on the CPU. Incoming text is vectorized and measured via cosine similarity against baseline task clusters. The mathematical evaluation overhead adds negligible latency to the request pipeline while drastically improving routing accuracy.

### 2. Extreme VRAM Optimization
Successfully deployed a 1-billion parameter language model onto a constrained 4GB VRAM GPU. By implementing 4-bit NormalFloat (NF4) quantization and configuring strict PyTorch device maps, the system maintains stable edge inference without triggering Out-Of-Memory (OOM) failures or relying on slow CPU swap memory.

### 3. Automated Cost Evasion & Telemetry
The gateway includes a high-contrast observability dashboard tracking system telemetry in real time. It monitors total edge offloads versus cloud invocations and calculates exact USD savings per localized request based on standard commercial API token pricing. 

### 4. Zero-Downtime Failover Mechanism
Engineered with strict fault tolerance. If the external Cloud API rate-limits, times out, or returns a 500-level exception, the gateway automatically intercepts the error state and reroutes the payload to the local edge GPU to ensure continuous application availability.

## Example System Behavior
* Input: "Refactor this code to remove redundant loops."
  * Action: Routed to Edge GPU (High cosine similarity to localized text manipulation).
  * Impact: Reduced API cost to $0.00.
* Input: "Design a database schema for a high-frequency trading platform."
  * Action: Routed to Cloud API (High cosine similarity to complex architectural reasoning).
