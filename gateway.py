import base64
import io
import json
import threading
import time
import numpy as np
import torch
import openai
from PIL import Image
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, TextIteratorStreamer
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="Streaming Multimodal AI Gateway", version="2.1.0")
cloud_client = openai.OpenAI(api_key="YOUR_OPENAI_API_KEY_HERE")

stats = {"cloud_calls": 0, "local_calls": 0, "estimated_savings_usd": 0.0}

class ChatRequest(BaseModel):
    prompt: str
    max_tokens: int = 150
    image_base64: str | None = None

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

# Vision Engine
vision_model_id = "vikhyatk/moondream2"
vision_tokenizer = AutoTokenizer.from_pretrained(vision_model_id, revision="2024-05-20")
vision_model = AutoModelForCausalLM.from_pretrained(
    vision_model_id, trust_remote_code=True, revision="2024-05-20", quantization_config=bnb_config, device_map="auto"
)
print("Multimodal Gateway Live!")

def semantic_route(prompt: str) -> str:
    prompt_emb = encoder.encode([prompt])
    local_score = np.max(cosine_similarity(prompt_emb, local_embeddings))
    cloud_score = np.max(cosine_similarity(prompt_emb, cloud_embeddings))
    return "local" if local_score >= cloud_score else "cloud"

@app.post("/v1/chat/completions/stream")
async def chat_stream_endpoint(request: ChatRequest):
    # 1. Local Vision Route
    if request.image_base64:
        stats["local_calls"] += 1
        stats["estimated_savings_usd"] += 0.015

        image_bytes = base64.b64decode(request.image_base64)
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        enc_image = vision_model.encode_image(image)
        response_text = vision_model.answer_question(enc_image, request.prompt, vision_tokenizer)

        def generate_vision_stream():
            header = {"routed_to": "edge_vision", "model_used": "Moondream2-Vision"}
            yield f"data: {json.dumps(header)}\n\n"
            for word in response_text.split(" "):
                yield f"data: {json.dumps({'token': word + ' '})}\n\n"
                time.sleep(0.02)

        return StreamingResponse(generate_vision_stream(), media_type="text/event-stream")

    # 2. Text Route (Local vs Cloud)
    decision = semantic_route(request.prompt)
    if decision == "local":
        stats["local_calls"] += 1
        stats["estimated_savings_usd"] += 0.002

        messages = [{"role": "user", "content": request.prompt}]
        formatted = text_tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = text_tokenizer(formatted, return_tensors="pt").to("cuda")

        streamer = TextIteratorStreamer(text_tokenizer, skip_prompt=True, skip_special_tokens=True)
        generation_kwargs = dict(**inputs, streamer=streamer, max_new_tokens=request.max_tokens, pad_token_id=text_tokenizer.eos_token_id)

        thread = threading.Thread(target=text_model.generate, kwargs=generation_kwargs)
        thread.start()

        def generate_local_stream():
            header = {"routed_to": "edge", "model_used": "Llama-3.2-1B-Local"}
            yield f"data: {json.dumps(header)}\n\n"
            for new_text in streamer:
                if new_text:
                    yield f"data: {json.dumps({'token': new_text})}\n\n"

        return StreamingResponse(generate_local_stream(), media_type="text/event-stream")
    else:
        stats["cloud_calls"] += 1
        cloud_response = cloud_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": request.prompt}],
            max_tokens=request.max_tokens,
            stream=True
        )

        def generate_cloud_stream():
            header = {"routed_to": "cloud", "model_used": "GPT-3.5-Turbo"}
            yield f"data: {json.dumps(header)}\n\n"
            for chunk in cloud_response:
                content = chunk.choices[0].delta.content
                if content:
                    yield f"data: {json.dumps({'token': content})}\n\n"

        return StreamingResponse(generate_cloud_stream(), media_type="text/event-stream")

@app.get("/v1/stats")
async def get_stats():
    return stats