import streamlit as st
import requests
import time
import base64

# 1. Page Config
st.set_page_config(
    page_title="Vision AI Gateway",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

GATEWAY_URL = "http://localhost:8000/v1/chat/completions"
STATS_URL = "http://localhost:8000/v1/stats"

# 2. Inject Custom CSS for Discord Design System
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&family=Space+Grotesk:wght@700;800&display=swap');

    .stApp {
        background-color: #0a0d3a !important; 
        font-family: 'Inter', sans-serif !important;
        color: #ffffff !important;
    }
    h1, h2, h3, h4 {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 800 !important;
        text-transform: uppercase !important;
        color: #ffffff !important;
    }
    [data-testid="stSidebar"] {
        background-color: #1e2353 !important;
        border-right: 2px solid #23272a !important;
    }
    .discord-card {
        background-color: #1e2353;
        border-radius: 16px;
        padding: 32px 24px;
        text-align: center;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
        border: 1px solid #23272a;
        margin-bottom: 24px;
    }
    .discord-card-primary {
        background-color: #5865f2;
        border-radius: 16px;
        padding: 32px 24px;
        text-align: center;
        box-shadow: 0 8px 24px rgba(88, 101, 242, 0.3);
    }
    .metric-value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 56px;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.05;
        margin-bottom: 8px;
    }
    .metric-label {
        font-family: 'Inter', sans-serif;
        font-size: 16px;
        font-weight: 700;
        color: #00b0f4;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .metric-label-white {
        color: #ffffff;
        opacity: 0.9;
    }
    .badge-edge {
        background: #35ed7e; 
        color: #000000; 
        padding: 8px 16px;
        border-radius: 12px;
        font-size: 14px;
        font-weight: 800;
        font-family: 'Space Grotesk', sans-serif;
        text-transform: uppercase;
        display: inline-block;
        margin-top: 8px;
    }
    .badge-vision {
        background: #00b0f4; /* Cyan for Vision */
        color: #000000;
        padding: 8px 16px;
        border-radius: 12px;
        font-size: 14px;
        font-weight: 800;
        font-family: 'Space Grotesk', sans-serif;
        text-transform: uppercase;
        display: inline-block;
        margin-top: 8px;
    }
    .badge-cloud {
        background: #ec48bd; 
        color: #ffffff;
        padding: 8px 16px;
        border-radius: 12px;
        font-size: 14px;
        font-weight: 800;
        font-family: 'Space Grotesk', sans-serif;
        text-transform: uppercase;
        display: inline-block;
        margin-top: 8px;
    }
    .stChatMessage {
        background-color: #23272a !important;
        border-radius: 16px !important;
        border: none !important;
        padding: 24px !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. Sidebar Controls & Vision Uploader
with st.sidebar:
    st.markdown("### ⚙️ GATEWAY CONTROL")
    max_tokens = st.slider("Max Generation Tokens", min_value=50, max_value=500, value=150, step=25)
    
    st.divider()
    
    st.markdown("### 📸 VISION INPUT")
    uploaded_image = st.file_uploader("Upload an image for Edge processing", type=["png", "jpg", "jpeg"])
    
    image_b64 = None
    if uploaded_image:
        image_bytes = uploaded_image.getvalue()
        image_b64 = base64.b64encode(image_bytes).decode('utf-8')
        st.image(image_bytes, caption="Image loaded in VRAM", use_column_width=True)

    st.divider()
    
    st.markdown("### 🖥️ HARDWARE")
    st.markdown("**Text Engine:** Llama 3.2 1B (NF4)")
    st.markdown("**Vision Engine:** Moondream2 (1.8B)")
    st.markdown("**Status:** <span style='color:#35ed7e; font-weight:bold;'>ONLINE</span>", unsafe_allow_html=True)
    
    st.divider()
    if st.button("🗑️ CLEAR SESSION", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 4. Main Header Section
st.title("DYNAMIC AI GATEWAY V2")
st.markdown("Automated multimodal routing engine. Text semantic routing + zero-cost edge vision analysis.")
st.markdown("<br>", unsafe_allow_html=True)

# 5. Fetch Telemetry Data
try:
    stats = requests.get(STATS_URL, timeout=2).json()
except Exception:
    stats = {"cloud_calls": 0, "local_calls": 0, "estimated_savings_usd": 0.0}

total_calls = stats.get('local_calls', 0) + stats.get('cloud_calls', 0)
local_ratio = (stats.get('local_calls', 0) / total_calls * 100) if total_calls > 0 else 100.0

# 6. Real-time Metric Cards
m_col1, m_col2, m_col3, m_col4 = st.columns(4)

with m_col1:
    st.markdown(f"""
        <div class="discord-card-primary">
            <div class="metric-value">${stats.get('estimated_savings_usd', 0.0):.3f}</div>
            <div class="metric-label metric-label-white">Total Saved</div>
        </div>
    """, unsafe_allow_html=True)

with m_col2:
    st.markdown(f"""
        <div class="discord-card">
            <div class="metric-value" style="color: #35ed7e;">{stats.get('local_calls', 0)}</div>
            <div class="metric-label">Edge Offloads</div>
        </div>
    """, unsafe_allow_html=True)

with m_col3:
    st.markdown(f"""
        <div class="discord-card">
            <div class="metric-value" style="color: #ec48bd;">{stats.get('cloud_calls', 0)}</div>
            <div class="metric-label">Cloud API Calls</div>
        </div>
    """, unsafe_allow_html=True)

with m_col4:
    st.markdown(f"""
        <div class="discord-card">
            <div class="metric-value" style="color: #00b0f4;">{local_ratio:.0f}%</div>
            <div class="metric-label">Edge Offload Ratio</div>
        </div>
    """, unsafe_allow_html=True)

# 7. Interactive Chat Memory
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if "image_bytes" in msg and msg["image_bytes"]:
            st.image(msg["image_bytes"], width=300)
        st.markdown(msg["content"])
        if "badge_html" in msg:
            st.markdown(msg["badge_html"], unsafe_allow_html=True)

# 8. Chat Input & Execution
if prompt := st.chat_input("Ask about an uploaded image or type a text prompt..."):
    
    # Store user message (and image if uploaded)
    user_msg = {"role": "user", "content": prompt}
    if uploaded_image:
        user_msg["image_bytes"] = uploaded_image.getvalue()
    st.session_state.messages.append(user_msg)
    
    with st.chat_message("user"):
        if uploaded_image:
            st.image(uploaded_image.getvalue(), width=300)
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Processing on Edge GPU..." if uploaded_image else "Analyzing intent..."):
            start_time = time.time()
            try:
                payload = {"prompt": prompt, "max_tokens": max_tokens}
                if image_b64:
                    payload["image_base64"] = image_b64
                    
                response = requests.post(GATEWAY_URL, json=payload).json()
                
                answer = response.get("response", "Error: Empty response.")
                routed_to = response.get("routed_to", "unknown")
                latency = time.time() - start_time
                
                st.markdown(answer)
                
                if routed_to == "edge_vision":
                    badge_html = f'<div class="badge-vision">📸 LOCAL VISION • {latency:.2f}S • $0.00</div>'
                elif routed_to == "edge":
                    badge_html = f'<div class="badge-edge">🟩 LOCAL TEXT • {latency:.2f}S • $0.00</div>'
                else:
                    badge_html = f'<div class="badge-cloud">🟦 CLOUD API • {latency:.2f}S • PREMIUM</div>'
                
                st.markdown(badge_html, unsafe_allow_html=True)
                
                st.session_state.messages.append({"role": "assistant", "content": answer, "badge_html": badge_html})
                st.rerun()

            except Exception as e:
                st.error(f"Gateway connection failed! Make sure Uvicorn is running. Error: {e}")