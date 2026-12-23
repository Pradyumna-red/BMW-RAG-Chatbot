import os
import streamlit as st
from rag_chatbot_pipeline import ClassBasedRAGChatbot

# 0. Configure page settings (must be the first Streamlit command)
st.set_page_config(
    page_title="Maxiimus — Your BMW Chatbot",
    page_icon="🏎️",
    layout="centered"
)

# Resolve paths relative to the script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AVATAR_PATH = os.path.join(SCRIPT_DIR, "Gemini_Generated_Image_jdjyctjdjyctjdjy.png")
USER_AVATAR_PATH = os.path.join(SCRIPT_DIR, "bmw-m-logo-stage-teaser.avif")

# Fallback if avatar image files are missing
ASSISTANT_AVATAR = AVATAR_PATH if os.path.exists(AVATAR_PATH) else "🤖"
USER_AVATAR = USER_AVATAR_PATH if os.path.exists(USER_AVATAR_PATH) else "🧑"

# App title styled with BMW M gradient
st.markdown('<div class="title-m">Maxiimus — BMW RAG Chatbot</div>', unsafe_allow_html=True)

# Custom CSS for BMW M Logo theme (dark/carbon background with Light Blue, Dark Blue, Red accents)
st.markdown("""
<style>
    /* Main app background color based on classic BMW M tricolor gradient (subtle & dark) */
    .stApp {
        background: linear-gradient(135deg, rgba(0, 138, 201, 0.07) 0%, rgba(43, 17, 90, 0.08) 50%, rgba(241, 26, 34, 0.07) 100%), #0b0c10;
        color: #e2e8f0;
    }
    
    /* Title text color styling with BMW M gradient */
    .title-m {
        font-family: 'Inter', sans-serif;
        background: -webkit-linear-gradient(0deg, #81C4FF 10%, #16588E 50%, #E7222E 90%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        text-align: center;
        margin-top: 1rem;
        margin-bottom: 2rem;
    }
    
    /* Customize chat message containers */
    div[data-testid="stChatMessage"] {
        background-color: #12141a;
        border: 1px solid #16588e33;
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        transition: border-color 0.3s ease, transform 0.2s ease;
    }
    
    div[data-testid="stChatMessage"]:hover {
        border-color: #16588e99;
        transform: translateY(-1px);
    }
    
    /* User chat message customization */
    div[data-testid="stChatMessage"] img[src*="user"] {
        border: 2px solid #81C4FF;
    }
    
    /* Source expanders styling */
    .streamlit-expanderHeader {
        background-color: #181b24 !important;
        border: 1px solid #16588e33 !important;
        border-radius: 8px !important;
        color: #81C4FF !important;
    }
    
    /* Chat input element styling */
    div[data-testid="stChatInput"] {
        border: 1px solid #16588e44 !important;
        border-radius: 10px !important;
        background-color: #12141a !important;
    }
    
    /* Customize scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #0b0c10;
    }
    ::-webkit-scrollbar-thumb {
        background: #1e2230;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #16588e;
    }
</style>
""", unsafe_allow_html=True)

# 1. Configure GEMINI_API_KEY in the environment for the ClassBasedRAGChatbot
gemini_key = None

try:
    # Prioritize Streamlit secrets
    if "GEMINI_API_KEY" in st.secrets:
        gemini_key = str(st.secrets["GEMINI_API_KEY"]).strip()
except Exception:
    pass

# Fallback to ambient environment variable if secrets are not defined
if not gemini_key:
    env_key = os.environ.get("GEMINI_API_KEY")
    if env_key:
        gemini_key = env_key.strip()

if gemini_key:
    os.environ["GEMINI_API_KEY"] = gemini_key
else:
    st.error("🔑 GEMINI_API_KEY is not set. Please set it in `.streamlit/secrets.toml` or as an environment variable.")
    st.stop()

# 2. Hardcode PDF Path (relative to the app)
HARDCODED_PDF = os.path.join(SCRIPT_DIR, "BMW-Group-Report-2025-en.pdf")

# Dynamic DB dir based on the PDF name to prevent data cross-contamination
PDF_BASE_NAME = os.path.splitext(os.path.basename(HARDCODED_PDF))[0]
DB_DIR = os.path.join(SCRIPT_DIR, f"rag_db_{PDF_BASE_NAME}")

# 3. Cache the Chatbot instance to load models only once
@st.cache_resource(show_spinner="Loading Maxiimus & Vector DB...")
def get_chatbot():
    bot = ClassBasedRAGChatbot(
        db_dir=DB_DIR,
        llm_model="gemini-2.5-flash"
    )
    
    # Only ingest PDF if DB folder doesn't exist or is empty
    if os.path.exists(DB_DIR) and len(os.listdir(DB_DIR)) > 0:
        print("SUCCESS: Loaded existing Vector DB!")
    elif os.path.exists(HARDCODED_PDF):
        print("Ingesting PDF for the first time...")
        bot.ingest_pdf(HARDCODED_PDF)
        print("SUCCESS: PDF Ingested!")
    else:
        print("ERROR: PDF not found!")
        return None
    return bot

# Initialize RAG chatbot
chatbot = get_chatbot()

if chatbot is None:
    st.error(f"❌ PDF not found at: `{HARDCODED_PDF}`")
    st.stop()

# Initialize chat history with a welcome message from Maxiimus
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Welcome Dear Bimmer, How can I be of help to you today?",
            "sources": []
        }
    ]

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    avatar = ASSISTANT_AVATAR if message["role"] == "assistant" else USER_AVATAR
    with st.chat_message(message["role"], avatar=avatar):
        if message["role"] == "assistant":
            st.markdown("##### Maxiimus")
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("View Source References"):
                for idx, src in enumerate(message["sources"], 1):
                    doc = src["document"]
                    st.write(f"**Reference {idx} — Page {doc.metadata.get('page')} (Score: {src['score']:.4f})**")
                    st.write(doc.page_content)

# Accept user input
if prompt := st.chat_input("Ask a question about the document..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message
    with st.chat_message("user", avatar=USER_AVATAR):
        st.markdown(prompt)

    # Display assistant response
    with st.chat_message("assistant", avatar=ASSISTANT_AVATAR):
        st.markdown("##### Maxiimus")
        with st.spinner("Retrieving and generating..."):
            try:
                # Reduced initial_k from 20 to 6 for much faster response times
                result = chatbot.ask(prompt, initial_k=6, final_k=3)
                answer = result.get("answer", "No answer generated.")
                sources = result.get("sources", [])
            except Exception as e:
                answer = f"⚠️ Error generating answer: {e}"
                sources = []

            # Display generated answer
            st.markdown(answer)
            
            # Display source expander if sources were retrieved
            if sources:
                with st.expander("View Source References"):
                    for idx, src in enumerate(sources, 1):
                        doc = src["document"]
                        st.write(f"**Reference {idx} — Page {doc.metadata.get('page')} (Score: {src['score']:.4f})**")
                        st.write(doc.page_content)

        # Add assistant message to chat history
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources
        })