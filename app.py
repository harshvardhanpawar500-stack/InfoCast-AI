import time
import base64
import requests
import streamlit as st
from datetime import datetime, timedelta

# ─────────────────────────────────────────────────────────────────────────────
# 🔑  API KEYS (PASTE YOUR KEYS HERE)
# ─────────────────────────────────────────────────────────────────────────────
NEWS_API_KEY   = "968c2a19c270403c9eb903efe5760a77"
MURF_API_KEY   = "ap2_9b7cdf3c-a861-4245-a2c9-bb2c82742afe"

NEWS_API_URL    = "https://newsapi.org/v2/top-headlines"
MURF_FALCON_URL = "https://global.api.murf.ai/v1/speech/stream"

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="InfoCast AI", page_icon="📻", layout="centered")

# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS — AUTHENTIC UI MATCHING YOUR SCREENSHOT
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500&display=swap');

  :root {
    --bg: #0d0f14; --surface: #151820; --border: #252830;
    --accent: #f5a623; --accent2: #e05c35; --text: #e8eaf0; --muted: #7a7f94;
  }

  html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important; color: var(--text) !important; font-family: 'DM Sans', sans-serif !important;
  }

  /* Header Branding */
  .hero-title { 
    font-family: 'Playfair Display', serif; font-size: 3.5rem; font-weight: 900; 
    background: linear-gradient(135deg, #f5a623 0%, #e05c35 100%); 
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-align: center; margin-bottom: 0;
  }
  
  /* Card and Labels from your screenshot */
  .card { 
    background: var(--surface); border: 1px solid var(--border); 
    border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem; 
  }
  .card-label { 
    font-size: 1rem; font-weight: 500; letter-spacing: 0.18em; 
    text-transform: uppercase; color: var(--muted); margin-bottom: 1.2rem; 
  }

  /* Dropdown Styling */
  [data-testid="stSelectbox"] > div > div {
    background: #1c1f28 !important; border: 1px solid var(--border) !important; border-radius: 8px !important;
  }

  /* Button and Hover Effect */
  [data-testid="stButton"] > button {
    width: 100%; padding: 0.8rem !important;
    background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
    color: #0d0f14 !important; font-weight: 600 !important; border: none !important;
    border-radius: 8px !important; transition: all 0.25s ease !important;
  }
  [data-testid="stButton"] > button:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0px 5px 15px rgba(245, 166, 35, 0.4) !important;
  }

  /* Source List Items */
  .source-item { padding: 0.8rem 0; border-bottom: 1px solid var(--border); }
  .source-item:last-child { border-bottom: none; }
  .source-name { color: var(--accent); font-weight: 600; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 1px; }
  .source-title { color: var(--text); font-size: 0.88rem; margin-top: 4px; display: block; }
</style>
""", unsafe_allow_html=True)

if 'articles' not in st.session_state: st.session_state.articles = None
if 'audio' not in st.session_state: st.session_state.audio = None

# ═════════════════════════════════════════════════════════════════════════════
# LOGIC
# ═════════════════════════════════════════════════════════════════════════════
def fetch_news(category, num):
    params = {"category": category.lower(), "language": "en", "pageSize": num, "apiKey": NEWS_API_KEY}
    try:
        r = requests.get(NEWS_API_URL, params=params, timeout=10)
        return r.json().get("articles", [])[:num]
    except: return []

def generate_script(articles):
    # IST Adjustment (9:50 AM IST)
    now_ist = datetime.utcnow() + timedelta(hours=5, minutes=30)
    hour = now_ist.hour
    greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening"
    
    script = f"{greeting}, world! I'm Max Sterling. Here is your Falcon-powered news briefing. "
    for a in articles:
        name = a.get('source', {}).get('name', 'Breaking News')
        script += f"From {name}: {a['title'].split(' - ')[0]}. "
    return script

def generate_audio(script):
    h = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
    d = {"voice_id": "Matthew", "text": script, "locale": "en-US", "model": "FALCON", "format": "MP3", "sampleRate": 24000, "channelType": "MONO"}
    res = requests.post(MURF_FALCON_URL, headers=h, json=d, stream=True)
    if res.status_code == 200:
        c = b""
        for chunk in res.iter_content(chunk_size=1024):
            if chunk: c += chunk
        return c
    return None

# ═════════════════════════════════════════════════════════════════════════════
# UI RENDERING
# ═════════════════════════════════════════════════════════════════════════════
st.markdown('<h1 class="hero-title">InfoCast AI</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align:center; color:#7a7f94; margin-bottom: 2.5rem;">Powered by Murf FALCON Model</p>', unsafe_allow_html=True)

# THE BRIEFING CARD
st.markdown('<div class="card"><div class="card-label">Select your briefing</div>', unsafe_allow_html=True)
c1, c2 = st.columns([3, 1])
with c1:
    cat = st.selectbox("Category", ["Technology", "Business", "General", "Science", "Health", "Sports"], label_visibility="collapsed")
with c2:
    num = st.selectbox("Count", [3, 4, 5], index=2, label_visibility="collapsed")
st.markdown('</div>', unsafe_allow_html=True)

if st.button("⚡ Generate Falcon Briefing"):
    with st.spinner("Processing your briefing..."):
        st.session_state.articles = fetch_news(cat, num)
        if st.session_state.articles:
            script = generate_script(st.session_state.articles)
            st.session_state.audio = generate_audio(script)
        else: st.error("Could not fetch news.")

# OUTPUT SECTION
if st.session_state.audio:
    st.success("Briefing ready!")
    st.audio(st.session_state.audio, format="audio/mp3")

    # THE SOURCES CARD
    st.markdown('<div class="card"><div class="card-label">News Sources</div>', unsafe_allow_html=True)
    for a in st.session_state.articles:
        name = a.get('source', {}).get('name', 'Unknown')
        title = a.get('title', 'Untitled').split(' - ')[0]
        st.markdown(f"""
            <div class="source-item">
                <span class="source-name">{name}</span>
                <span class="source-title">{title}</span>
            </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)