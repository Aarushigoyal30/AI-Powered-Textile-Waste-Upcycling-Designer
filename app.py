import streamlit as st
import os
import base64
import json
from PIL import Image
from groq import Groq
from dotenv import load_dotenv
import random
import time
import textilenet_utility # Global local model utility
import dynamic_utils # New dynamic web features

# Load environment variables
load_dotenv()

# Initialize session state variables
if 'fabric_guess' not in st.session_state:
    st.session_state['fabric_guess'] = None
if 'confidence' not in st.session_state:
    st.session_state['confidence'] = 0
if 'suggestions' not in st.session_state:
    st.session_state['suggestions'] = None
if 'detected_color' not in st.session_state:
    st.session_state['detected_color'] = "Unknown"
if 'texture_analysis' not in st.session_state:
    st.session_state['texture_analysis'] = None

# --- CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="Kauriosity | TextileNet + Shopping",
    page_icon="🧶",
    layout="wide",
)

# Custom CSS for Premium Look
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #f0f2f6;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        border: none;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #45a049;
        transform: scale(1.02);
    }
    .shop-btn {
        display: inline-block;
        width: 100%;
        text-align: center;
        padding: 10px;
        margin-top: 5px;
        border-radius: 8px;
        text-decoration: none;
        font-weight: bold;
        font-size: 0.9em;
    }
    .amazon-btn {
        background-color: #ff9900;
        color: #000000 !important;
    }
    .myntra-btn {
        background-color: #ff3f6c;
        color: #ffffff !important;
    }
    .suggestion-card {
        background-color: #1e2129;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #30363d;
        margin-bottom: 20px;
    }
    .fabric-badge {
        background-color: #3d444d;
        color: #58a6ff;
        padding: 5px 15px;
        border-radius: 20px;
        font-size: 0.9em;
        font-weight: bold;
    }
    .confidence-score {
        color: #6a737d;
        font-size: 0.8em;
        margin-top: 5px;
    }
</style>
""", unsafe_allow_html=True)

# --- UTILS ---
def encode_image(image_file):
    return base64.b64encode(image_file.getvalue()).decode('utf-8')

def clean_json(text):
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def get_groq_suggestions(fabric_guess, image_base64, api_key):
    """Hybrid Analysis: Uses Vision AI to verify the local model's guess and suggest products."""
    client = Groq(api_key=api_key)
    
    # List of known categories from the user's dataset to guide Groq
    dataset_categories = [
        "Acrylic", "Artificial_fur", "Artificial_leather", "Blended", 
        "Chenille", "Corduroy", "Cotton", "Denim", "Felt", 
        "Fleece", "Linen", "Lut", "Nylon", "Polyester", "Satin", 
        "Silk", "Velvet", "Wool"
    ]
    
    prompt = f"""
    Analyze this fabric image.
    1. Identify the fabric type. Local analysis thought it might be '{fabric_guess}', but please verify. 
       Is it one of these: {", ".join(dataset_categories)}? Or something else?
    2. Detect the dominant color.
    3. Suggest 3 creative upcycled products for this specific color and fabric.
    
    Return ONLY a JSON: 
    {{
        "verified_fabric": "Final Fabric Name",
        "detected_color": "color",
        "suggestions": [
            {{"title": "Title 1", "description": "Desc 1"}},
            {{"title": "Title 2", "description": "Desc 2"}},
            {{"title": "Title 3", "description": "Desc 3"}}
        ]
    }}
    """
    try:
        completion = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct", 
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}}
                ]
            }],
            temperature=0.2 # Lower temperature for better accuracy
        )
        content = clean_json(completion.choices[0].message.content)
        res = json.loads(content)
        return res.get('verified_fabric', fabric_guess), res.get('detected_color', 'Unknown'), res.get('suggestions', [])
    except Exception as e:
        st.error(f"Groq Analysis Error: {e}")
        return fabric_guess, "Unknown", []

def get_dataset_samples(fabric_name):
    base_path = "dataset_unzipped/dataset"
    if not os.path.exists(base_path): return []
    # Try exact match, then folder-friendly version, then fuzzy
    options = [fabric_name, fabric_name.replace(" ", "_"), fabric_name.capitalize()]
    
    fabric_dir = None
    for opt in options:
        path = os.path.join(base_path, opt)
        if os.path.exists(path):
            fabric_dir = path
            break
            
    if not fabric_dir:
        for d in os.listdir(base_path):
            if fabric_name.lower() in d.lower():
                fabric_dir = os.path.join(base_path, d)
                break
    
    if not fabric_dir or not os.path.exists(fabric_dir): return []
    images = [f for f in os.listdir(fabric_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    random.shuffle(images)
    return [os.path.join(fabric_dir, img) for img in images[:4]]

# --- UI LAYOUT ---
st.title("🧶 Kauriosity: Smart Textile Upcycler")
st.markdown("Specialized Detection with TextileNet & AI-Powered Shopping Recommendations.")

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Groq API Key (for Ideas)", type="password", value=os.getenv("GROQ_API_KEY", ""))
    st.markdown("---")
    st.info("💡 Local TextileNet + Dynamic Product Fetching.")

uploaded_file = st.file_uploader("Upload Fabric Image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Source Fabric")
        img = Image.open(uploaded_file).convert("RGB")
        st.image(img, use_container_width=True)
        
        if st.button("Deep Scan with Hybrid AI"):
            with st.spinner("Analyzing fibers & global patterns..."):
                try:
                    # 1. LOCAL DETECTION (Texture Focus)
                    local_label, conf = textilenet_utility.get_textilenet_prediction(img)
                    
                    # 2. VISION VERIFICATION (Object & Context Focus)
                    if api_key:
                        encoded = encode_image(uploaded_file)
                        verified_fabric, color, suggestions = get_groq_suggestions(local_label, encoded, api_key)
                        
                        # CONSENSUS LOGIC: Best Guess Priority
                        st.session_state['fabric_guess'] = verified_fabric
                        st.session_state['texture_analysis'] = local_label
                        st.session_state['confidence'] = conf
                        st.session_state['detected_color'] = color
                        st.session_state['suggestions'] = suggestions
                    else:
                        st.session_state['fabric_guess'] = local_label
                        st.session_state['suggestions'] = None
                except Exception as e:
                    st.error(f"Analysis Error: {e}")

    if st.session_state['fabric_guess'] is not None:
        fabric = st.session_state['fabric_guess']
        conf = st.session_state.get('confidence', 0)
        texture = st.session_state.get('texture_analysis', 'Unknown')
        color = st.session_state.get('detected_color', 'Unknown')
        
        with col2:
            st.markdown(f"### Detected: <span class='fabric-badge'>{fabric}</span>", unsafe_allow_html=True)
            st.markdown(f"""
            <div class='confidence-score'>
                <b>AI Consensus Result:</b> {fabric} ({color})<br>
                <b>Macro Identification:</b> {fabric}<br>
                <b>Micro-Texture Analysis:</b> {texture}
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("#### 📚 Reference Library")
            samples = get_dataset_samples(fabric)
            if samples:
                cols = st.columns(4)
                for i, s_path in enumerate(samples):
                    with cols[i]: st.image(s_path, use_container_width=True)
            else:
                st.info("No library samples found.")

            if st.session_state.get('suggestions'):
                st.markdown("---")
                st.markdown("### ✨ Suggested Upcycles (Live Fetch)")
                for sug in st.session_state['suggestions']:
                    st.markdown(f"<div class='suggestion-card'>", unsafe_allow_html=True)
                    sc1, sc2 = st.columns([1, 2])
                    
                    # Construct a clear query for the product image
                    product_query = f"{color} {fabric} {sug['title']} upcycled product"
                    
                    with sc1:
                        # 0. Sleep briefly to avoid DDG rate limits
                        time.sleep(1.0)
                        
                        # 1. Fetch search result URL
                        web_url = dynamic_utils.fetch_product_image(product_query)
                        
                        # 2. Download actual image data to bypass hotlinking protection
                        if web_url:
                            img_data = dynamic_utils.get_image_data(web_url)
                            if img_data:
                                st.image(img_data, caption=sug['title'], use_container_width=True)
                            else:
                                st.image("https://via.placeholder.com/300?text=Image+Blocked", use_container_width=True)
                        else:
                            st.image("https://via.placeholder.com/300?text=Finding+Concept...", use_container_width=True)
                            
                    with sc2:
                        st.markdown(f"#### {sug['title']}")
                        st.write(sug['description'])
                        
                        # Dynamic Shopping Links
                        links = dynamic_utils.generate_shopping_links(product_query)
                        st.markdown(f'<a href="{links["amazon"]}" target="_blank" class="shop-btn amazon-btn">🛒 Buy on Amazon</a>', unsafe_allow_html=True)
                        st.markdown(f'<a href="{links["myntra"]}" target="_blank" class="shop-btn myntra-btn">🛍️ Shop on Myntra</a>', unsafe_allow_html=True)
                        
                    st.markdown("</div>", unsafe_allow_html=True)
            elif not api_key:
                st.warning("Enter Groq API Key to see live shopping ideas.")
