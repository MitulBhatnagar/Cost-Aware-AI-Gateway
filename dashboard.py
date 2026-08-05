import streamlit as st
import requests
import time

# 1. Page Config
st.set_page_config(
    page_title="AI Edge Gateway",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

GATEWAY_URL = "http://localhost:8000/v1/chat/completions"
STATS_URL = "http://localhost:8000/v1/stats"

# 2. Inject Custom CSS for Discord Design System
st.markdown("""
<style>
    /* Import Google Fonts to match ABC Ginto Nord (Space Grotesk) and ggsans (Inter) */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&family=Space+Grotesk:wght@700;800&display=swap');

    /* Deep-Indigo Canvas & Base Fonts */
    .stApp {
        background-color: #0a0d3a !important; 
        font-family: 'Inter', sans-serif !important;
        color: #ffffff !important;
    }
    
    /* Heavy Display Typography */
    h1, h2, h3, h4 {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 800 !important;
        text-transform: uppercase !important;
        letter-spacing: 0px !important;
        color: #ffffff !important;
    }

    /* Raised Indigo Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1e2353 !important;
        border-right: 2px solid #23272a !important;
    }

    /* Stat Cards - Raised Indigo with 16px Radius */
    .discord-card {
        background-color: #1e2353;
        border-radius: 16px;
        padding: 32px 24px;
        text-align: center;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
        border: 1px solid #23272a;
        margin-bottom: 24px;
    }
    
    /* Blurple Accent Card */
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
        color: #00b0f4; /* Link Cyan */
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .metric-label-white {
        color: #ffffff;
        opacity: 0.9;
    }

    /* High-Intent Badges */
    .badge-edge {
        background: #35ed7e; /* Electric Green */
        color: #000000; /* Dark Ink */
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
        background: #ec48bd; /* Vibrant Magenta */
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

    /* Chat Messages - Onyx Bubbles */
    .stChatMessage {
        background-color: #23272a !important;
        border-radius: 16px !important;
        border: none !important;
        padding: 24px !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. Sidebar Controls
with st.sidebar:
    st.markdown("### ⚙️ GATEWAY CONTROL")
    st.caption("Local Edge Engine v1.0.0")
    
    st.divider()
    
    max_tokens = st.slider("Max Generation Tokens", min_value=50, max_value=500, value=150, step=25)
    
    st.divider()
    
    st.markdown("### 🖥️ HARDWARE")
    st.markdown("**Engine:** Llama 3.2 1B (NF4)")
    st.markdown("**GPU:** GTX 1650 (4GB VRAM)")
    st.markdown("**Status:** <span style='color:#35ed7e; font-weight:bold;'>ONLINE</span>", unsafe_allow_html=True)
    
    st.divider()
    if st.button("🗑️ CLEAR SESSION", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 4. Main Header Section
st.title("DYNAMIC AI GATEWAY")
st.markdown("Automated inference routing engine prioritizing zero-cost local GPU compute before bursting to cloud APIs.")
st.markdown("<br>", unsafe_allow_html=True)

# 5. Fetch Telemetry Data (With Timeout Safety)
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
            <div class="metric-label">Edge GPU Offloads</div>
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
        st.markdown(msg["content"])
        if "badge_html" in msg:
            st.markdown(msg["badge_html"], unsafe_allow_html=True)

# 8. Chat Input & Execution
if prompt := st.chat_input("Ask a question (e.g., 'Summarize this' vs 'Calculate that')..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing vector embeddings..."):
            start_time = time.time()
            try:
                response = requests.post(GATEWAY_URL, json={"prompt": prompt, "max_tokens": max_tokens}).json()
                
                answer = response.get("response", "Error: Empty response.")
                routed_to = response.get("routed_to", "unknown")
                latency = time.time() - start_time
                
                st.markdown(answer)
                
                if "edge" in routed_to:
                    badge_html = f'<div class="badge-edge">🟩 OFFLOADED TO GPU • {latency:.2f}S • $0.00</div>'
                else:
                    badge_html = f'<div class="badge-cloud">🟦 ROUTED TO CLOUD • {latency:.2f}S • PREMIUM</div>'
                
                st.markdown(badge_html, unsafe_allow_html=True)
                
                st.session_state.messages.append({"role": "assistant", "content": answer, "badge_html": badge_html})
                st.rerun()

            except Exception as e:
                st.error("Gateway connection failed! Make sure Uvicorn is running in Terminal 1.")