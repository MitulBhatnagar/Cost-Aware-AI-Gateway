import streamlit as st
import requests
import json
import base64
import time

st.set_page_config(
    page_title="Streaming AI Gateway",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

STREAM_URL = "http://localhost:8000/v1/chat/completions/stream"
STATS_URL = "http://localhost:8000/v1/stats"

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
        background: #35ed7e; color: #000000; padding: 6px 12px; border-radius: 8px;
        font-size: 12px; font-weight: 800; font-family: 'Space Grotesk', sans-serif;
        text-transform: uppercase; display: inline-block; margin-top: 8px;
    }
    .badge-vision {
        background: #00b0f4; color: #000000; padding: 6px 12px; border-radius: 8px;
        font-size: 12px; font-weight: 800; font-family: 'Space Grotesk', sans-serif;
        text-transform: uppercase; display: inline-block; margin-top: 8px;
    }
    .badge-cloud {
        background: #ec48bd; color: #ffffff; padding: 6px 12px; border-radius: 8px;
        font-size: 12px; font-weight: 800; font-family: 'Space Grotesk', sans-serif;
        text-transform: uppercase; display: inline-block; margin-top: 8px;
    }
    .stChatMessage {
        background-color: #23272a !important;
        border-radius: 16px !important;
        border: none !important;
        padding: 24px !important;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### GATEWAY CONTROL")
    max_tokens = st.slider("Max Generation Tokens", min_value=50, max_value=500, value=150, step=25)
    st.divider()

    st.markdown("### 📊 DATA AGENT INPUT")
    uploaded_csv = st.file_uploader("Upload CSV for autonomous analysis", type=["csv"])
    csv_data = None
    if uploaded_csv:
        csv_data = uploaded_csv.getvalue().decode('utf-8')
        st.success(f"Loaded {uploaded_csv.name} into memory.")

    st.divider()
    
    st.markdown("### 🖥️ HARDWARE")
    
    st.markdown("### VISION INPUT")
    uploaded_image = st.file_uploader("Upload an image for Edge processing", type=["png", "jpg", "jpeg"])
    image_b64 = None
    if uploaded_image:
        image_bytes = uploaded_image.getvalue()
        image_b64 = base64.b64encode(image_bytes).decode('utf-8')
        st.image(image_bytes, caption="Loaded in VRAM", use_column_width=True)
    
    st.divider()
    
    if st.button("CLEAR SESSION", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.title("Cost-Aware AI Gateway")
st.markdown("Real-time token streaming over Server-Sent Events (SSE).")
st.markdown("<br>", unsafe_allow_html=True)

try:
    stats = requests.get(STATS_URL, timeout=2).json()
except Exception:
    stats = {"cloud_calls": 0, "local_calls": 0, "estimated_savings_usd": 0.0}

total_calls = stats.get('local_calls', 0) + stats.get('cloud_calls', 0)
local_ratio = (stats.get('local_calls', 0) / total_calls * 100) if total_calls > 0 else 100.0

m_col1, m_col2, m_col3, m_col4 = st.columns(4)
with m_col1:
    st.markdown(f'<div class="discord-card-primary"><div class="metric-value">${stats.get("estimated_savings_usd", 0.0):.3f}</div><div class="metric-label metric-label-white">Total Saved</div></div>', unsafe_allow_html=True)
with m_col2:
    st.markdown(f'<div class="discord-card"><div class="metric-value" style="color: #35ed7e;">{stats.get("local_calls", 0)}</div><div class="metric-label">Edge Offloads</div></div>', unsafe_allow_html=True)
with m_col3:
    st.markdown(f'<div class="discord-card"><div class="metric-value" style="color: #ec48bd;">{stats.get("cloud_calls", 0)}</div><div class="metric-label">Cloud API Calls</div></div>', unsafe_allow_html=True)
with m_col4:
    st.markdown(f'<div class="discord-card"><div class="metric-value" style="color: #00b0f4;">{local_ratio:.0f}%</div><div class="metric-label">Edge Ratio</div></div>', unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if "image_bytes" in msg and msg["image_bytes"]:
            st.image(msg["image_bytes"], width=300)
        st.markdown(msg["content"])
        if "badge_html" in msg:
            st.markdown(msg["badge_html"], unsafe_allow_html=True)

if prompt := st.chat_input("Enter prompt..."):
    user_msg = {"role": "user", "content": prompt}
    if uploaded_image:
        user_msg["image_bytes"] = uploaded_image.getvalue()
    st.session_state.messages.append(user_msg)

    with st.chat_message("user"):
        if uploaded_image:
            st.image(uploaded_image.getvalue(), width=300)
        st.markdown(prompt)

    with st.chat_message("assistant"):
        payload = {"prompt": prompt, "max_tokens": max_tokens}
        if image_b64:
            payload["image_base64"] = image_b64
        # Added CSV logic to the payload
        if csv_data:
            payload["csv_data"] = csv_data

        start_time = time.time()
        
        def stream_generator():
            response = requests.post(STREAM_URL, json=payload, stream=True)
            routed_to = "unknown"
            full_text = ""

            for line in response.iter_lines():
                if line:
                    decoded = line.decode('utf-8')
                    if decoded.startswith("data: "):
                        data = json.loads(decoded[6:])
                        if "routed_to" in data:
                            routed_to = data["routed_to"]
                            st.session_state["current_routed_to"] = routed_to
                        elif "token" in data:
                            token = data["token"]
                            full_text += token
                            yield token
            
            st.session_state["last_full_text"] = full_text

        full_response = st.write_stream(stream_generator())
        latency = time.time() - start_time
        routed_to = st.session_state.get("current_routed_to", "edge")

        # Added dynamic routing UI rendering for the Python Sandbox
        if routed_to == "edge_vision":
            badge_html = f'<div class="badge-vision">LOCAL VISION • {latency:.2f}S • $0.00</div>'
        elif routed_to == "data_agent":
            badge_html = f'<div class="badge-edge" style="background: #f1c40f;">🐍 PYTHON SANDBOX • {latency:.2f}S</div>'
        elif routed_to == "edge":
            badge_html = f'<div class="badge-edge">LOCAL TEXT • {latency:.2f}S • $0.00</div>'
        else:
            badge_html = f'<div class="badge-cloud">CLOUD API • {latency:.2f}S • PREMIUM</div>'

        st.markdown(badge_html, unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": full_response, "badge_html": badge_html})