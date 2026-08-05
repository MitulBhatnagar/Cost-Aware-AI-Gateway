import requests

url = "http://localhost:8000/v1/chat/completions"

print("--- ROUTING TEST START ---")

# Test 1: Simple formatting task (Should route to local GPU)
payload_local = {
    "prompt": "Summarize this sentence: Enterprise AI is expensive.",
    "max_tokens": 20
}
print("\n[Test 1] Sending simple prompt...")
res_local = requests.post(url, json=payload_local)
print("Response:", res_local.json())

# Test 2: Complex mathematical task (Should route to Cloud -> Failover)
payload_cloud = {
    "prompt": "Calculate the time complexity of a recursive Fibonacci sequence.",
    "max_tokens": 20
}
print("\n[Test 2] Sending complex prompt...")
res_cloud = requests.post(url, json=payload_cloud)
print("Response:", res_cloud.json())