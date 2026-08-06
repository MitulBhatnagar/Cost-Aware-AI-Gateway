import time
import torch
import numpy as np
import base64
import io
from PIL import Image
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import openai

app = FastAPI(title="Vision-Enabled AI Gateway", version="2.0.0")
cloud_client = openai.OpenAI(api_key="YOUR_OPENAI_API_KEY_HERE")

stats = {"cloud_calls": 0, "local_calls": 0, "estimated_savings_usd": 0.0}

class ChatRequest(BaseModel):
    prompt: str
    max_tokens: int = 150
    image_base64: str | None = None  # New Vision Parameter

print("Loading Semantic Router (CPU)...")
encoder = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
local_examples = ["Summarize this article", "Format this text", "Fix the grammar", "Translate to French"]
cloud_examples = ["Write a complex python script", "Calculate time complexity", "Explain quantum physics"]
local_embeddings = encoder.encode(local_examples)
cloud_embeddings = encoder.encode(cloud_examples)

print("Loading Edge Text & Vision Models (GPU)...")
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
)

# Text Engine
text_tokenizer = AutoTokenizer.from_pretrained("unsloth/Llama-3.2-1B-Instruct")
text_model = AutoModelForCausalLM.from_pretrained(
    "unsloth/Llama-3.2-1B-Instruct", quantization_config=bnb_config, device_map="auto"
)

# Vision Engine (Moondream2)
vision_model_id = "vikhyatk/moondream2"
vision_tokenizer = AutoTokenizer.from_pretrained(vision_model_id, revision="2024-05-20")
vision_model = AutoModelForCausalLM.from_pretrained(
    vision_model_id, trust_remote_code=True, revision="2024-05-20", quantization_config=bnb_config, device_map="auto"
)
print("🚀 Multimodal Gateway Live!")

def semantic_route(prompt: str) -> str:
    prompt_emb = encoder.encode([prompt])
    local_score = np.max(cosine_similarity(prompt_emb, local_embeddings))
    cloud_score = np.max(cosine_similarity(prompt_emb, cloud_embeddings))
    return "local" if local_score >= cloud_score else "cloud"

@app.post("/v1/chat/completions")
async def chat_endpoint(request: ChatRequest):
    # 1. Vision Routing Override
    if request.image_base64:
        stats["local_calls"] += 1
        stats["estimated_savings_usd"] += 0.015 # Vision APIs are expensive
        print("👁️ [VISION MATCH] Processing image locally...")
        
        image_bytes = base64.b64decode(request.image_base64)
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        
        enc_image = vision_model.encode_image(image)
        response = vision_model.answer_question(enc_image, request.prompt, vision_tokenizer)
        
        return {
            "model_used": "Moondream2-Vision",
            "routed_to": "edge_vision",
            "response": response
        }

    # 2. Standard Text Routing
    decision = semantic_route(request.prompt)
    if decision == "local":
        stats["local_calls"] += 1
        stats["estimated_savings_usd"] += 0.002
        
        messages = [{"role": "user", "content": request.prompt}]
        formatted = text_tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = text_tokenizer(formatted, return_tensors="pt").to("cuda")
        outputs = text_model.generate(**inputs, max_new_tokens=request.max_tokens, pad_token_id=text_tokenizer.eos_token_id)
        
        return {
            "model_used": "Llama-3.2-1B-Local",
            "routed_to": "edge",
            "response": text_tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)
        }
    else:
        stats["cloud_calls"] += 1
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

@app.get("/v1/stats")
async def get_stats():
    return stats