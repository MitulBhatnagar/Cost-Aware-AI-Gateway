import time
import torch
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import openai

app = FastAPI(title="Cost-Aware AI Gateway", version="1.0.0")
cloud_client = openai.OpenAI(api_key="YOUR_OPENAI_API_KEY_HERE")

# Telemetry State
stats = {"cloud_calls": 0, "local_calls": 0, "estimated_savings_usd": 0.0}

class ChatRequest(BaseModel):
    prompt: str
    max_tokens: int = 150

print("Loading Semantic Router (CPU)...")
encoder = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')

# Semantic Routing Examples
local_examples = ["Summarize this article", "Format this text", "Fix the grammar", "Translate to French", "Write a polite email"]
cloud_examples = ["Write a complex python script", "Calculate the time complexity", "Solve this advanced math problem", "Explain quantum physics"]

local_embeddings = encoder.encode(local_examples)
cloud_embeddings = encoder.encode(cloud_examples)

print("Loading Local Llama Engine (GPU)...")
model_id = "unsloth/Llama-3.2-1B-Instruct"
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
)

tokenizer = AutoTokenizer.from_pretrained(model_id)
tokenizer.pad_token = tokenizer.eos_token
model = AutoModelForCausalLM.from_pretrained(
    model_id, quantization_config=bnb_config, device_map="auto"
)
print("🚀 Enterprise Gateway Live!")

def semantic_route(prompt: str) -> str:
    """Routes based on mathematical vector similarity rather than keywords."""
    prompt_emb = encoder.encode([prompt])
    local_score = np.max(cosine_similarity(prompt_emb, local_embeddings))
    cloud_score = np.max(cosine_similarity(prompt_emb, cloud_embeddings))
    
    return "local" if local_score >= cloud_score else "cloud"

def generate_local_clean(prompt: str, max_tokens: int) -> str:
    messages = [{"role": "user", "content": prompt}]
    formatted_prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    
    inputs = tokenizer(formatted_prompt, return_tensors="pt").to("cuda")
    outputs = model.generate(**inputs, max_new_tokens=max_tokens, pad_token_id=tokenizer.eos_token_id)
    
    response_tokens = outputs[0][inputs.input_ids.shape[1]:]
    return tokenizer.decode(response_tokens, skip_special_tokens=True)

@app.post("/v1/chat/completions")
async def chat_endpoint(request: ChatRequest):
    decision = semantic_route(request.prompt)
    
    if decision == "local":
        stats["local_calls"] += 1
        stats["estimated_savings_usd"] += 0.002
        print(f"🟩 [LOCAL VECTOR MATCH] Offloaded to GPU | Saved: ${stats['estimated_savings_usd']:.3f}")
        
        return {
            "model_used": "Llama-3.2-1B-Local",
            "routed_to": "edge",
            "cost_usd": 0.0,
            "response": generate_local_clean(request.prompt, request.max_tokens)
        }
        
    elif decision == "cloud":
        try:
            stats["cloud_calls"] += 1
            print("🟦 [CLOUD VECTOR MATCH] Routing to OpenAI...")
            cloud_response = cloud_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": request.prompt}],
                max_tokens=request.max_tokens
            )
            return {
                "model_used": "GPT-3.5-Turbo",
                "routed_to": "cloud",
                "response": cloud_response.choices[0].message.content
            }
        except Exception:
            print("⚠️ [FAILOVER] Cloud unreachable. Intercepting and falling back to GPU...")
            stats["local_calls"] += 1
            return {
                "model_used": "Llama-3.2-1B-Local (Failover)",
                "routed_to": "edge_failover",
                "cost_usd": 0.0,
                "response": generate_local_clean(request.prompt, request.max_tokens)
            }

@app.get("/v1/stats")
async def get_stats():
    return stats