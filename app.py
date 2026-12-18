import hashlib
import streamlit as st
from google import genai

from config import get_api_key
from backend.document_loader import process_document
from backend.vector_store import VectorStore
from backend.ai_engine import chat_with_sources
from backend.study_generator import generate_study_material, generate_audio_script
from backend.audio_generator import create_audio

st.set_page_config(page_title="MindNote AI", page_icon="🧠", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:#0B0D17;}
section[data-testid="stSidebar"] {background:#111522;border-right:1px solid #252A3B;}
.main .block-container {max-width:1250px;padding-top:2.2rem;padding-bottom:3rem;}
.brand {font-size:27px;font-weight:800;color:white;letter-spacing:-1px;}
.brand span {color:#9A8CFF;}
.brand-subtitle {color:#858DA5;font-size:11px;letter-spacing:1px;margin-bottom:25px;}
.hero {background:linear-gradient(120deg,#191D35,#222044 55%,#30265A);border:1px solid #39335E;padding:34px;border-radius:20px;margin-bottom:25px;}
.hero h1 {font-size:36px;color:white;font-weight:800;letter-spacing:-1.5px;margin:8px 0;}
.hero p {color:#C0BED9;font-size:15px;margin:0;}
.feature-card,.stat-card {background:#141A2A;border:1px solid #292F44;border-radius:16px;padding:20px;min-height:145px;}
.feature-icon {font-size:27px;margin-bottom:10px;}
.feature-title {color:white;font-size:17px;font-weight:700;margin-bottom:7px;}
.feature-description {color:#969EB5;font-size:13px;line-height:1.6;}
.stat-number {font-size:26px;font-weight:800;color:#A99AFF;}
.stat-label {font-size:11px;color:#939BB0;}
.stButton>button {border-radius:10px;border:1px solid #39335E;background:#252044;color:white;font-weight:600;}
.stButton>button:hover {border-color:#9A8CFF;background:#30285B;color:white;}
.stDownloadButton>button {background:#7462DF;color:white;border:0;}
div[data-testid="stChatMessage"] {background:#141A2A;border:1px solid #292F44;border-radius:14px;}
div[data-testid="stFileUploader"] {background:#171D2D;border:1px dashed #555078;border-radius:12px;padding:12px;}
h1,h2,h3 {color:#F5F4FF;}
</style>
""", unsafe_allow_html=True)

defaults = {
    "documents": [], "processed_files": set(), "chat_history": [],
    "audio_script": "", "audio_data": None, "study_result": "",
    "client": None, "vector_store": None
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

api_key = get_api_key()
if api_key and st.session_state.client is None:
    try:
        st.session_state.client = genai.Client(api_key=api_key)
        st.session_state.vector_store = VectorStore(st.session_state.client)
    except Exception as e:
        st.error(f"AI initialization failed: {e}")
elif not api_key:
    st.session_state.client = None

with st.sidebar:
    st.markdown('<div class="brand">MindNote<span>.</span></div><div class="brand-subtitle">YOUR AI KNOWLEDGE WORKSPACE</div>', unsafe_allow_html=True)
    page = st.radio("Workspace", ["Home", "AI Chat", "Audio Overview", "Study Tools"], label_visibility="collapsed")
    st.divider()
    st.markdown("### 📚 Your Sources")
    uploads = st.file_uploader("Upload documents", type=["pdf", "docx", "txt"], accept_multiple_files=True)
    if uploads and st.session_state.client:
        for file in uploads:
            digest = hashlib.sha256(file.getvalue()).hexdigest()
            if digest not in st.session_state.processed_files:
                try:
                    with st.spinner(f"Processing {file.name}..."):
                        chunks = process_document(file)
                        st.session_state.vector_store.add_documents(chunks)
                        st.session_state.documents.append({"name": file.name, "chunks": len(chunks)})
                        st.session_state.processed_files.add(digest)
                    st.success(f"Added {file.name}")
                except Exception as e:
                    st.error(f"Could not process {file.name}: {e}")
    elif uploads and not st.session_state.client:
        st.warning("Add your Gemini API key to process documents.")
    if st.session_state.documents:
        st.caption(f"{len(st.session_state.documents)} documents added")
        for doc in st.session_state.documents:
            st.caption(f"📄 {doc['name']}")
    else:
        st.caption("No documents uploaded yet.")
    st.divider()
    st.caption("Powered by Google Gemini · MindNote AI")

def heading(title, description):
    st.title(title)
    st.caption(description)

def material_text():
    docs = st.session_state.vector_store.documents
    return "\n\n".join(f"SOURCE: {d['source']}\n{d['text']}" for d in docs)[:40000]

if page == "Home":
    st.markdown("""
    <div class="hero">
      <div style="color:#B7A9FF;font-size:12px;font-weight:700;letter-spacing:2px;">YOUR PERSONAL AI RESEARCH ASSISTANT</div>
      <h1>Think smarter. Learn faster.</h1>
      <p>Bring your documents together, explore ideas, generate insights and turn information into knowledge.</p>
    </div>
    """, unsafe_allow_html=True)
    a,b,c = st.columns(3)
    for col, number, label in [(a,"01","AI POWERED RESEARCH"),(b,"02","AUDIO LEARNING"),(c,"03","SMART STUDY TOOLS")]:
        with col:
            st.markdown(f'<div class="stat-card"><div class="stat-number">{number}</div><div class="stat-label">{label}</div></div>', unsafe_allow_html=True)
    st.subheader("Explore your workspace")
    c1,c2,c3 = st.columns(3)
    cards = [
        (c1,"💬","AI Chat","Ask questions about your documents and get source-grounded answers.","Open AI Chat"),
        (c2,"🎧","Audio Overview","Transform study material into an audio discussion.","Open Audio Overview"),
        (c3,"✨","Study Tools","Generate summaries, quizzes, flashcards and study guides.","Open Study Tools")
    ]
    for col, icon, title, desc, button in cards:
        with col:
            st.markdown(f'<div class="feature-card"><div class="feature-icon">{icon}</div><div class="feature-title">{title}</div><div class="feature-description">{desc}</div></div>', unsafe_allow_html=True)
            if st.button(button, use_container_width=True):
                st.session_state.home_destination = title
                st.rerun()
    destination = st.session_state.pop("home_destination", None)
    if destination:
        st.session_state["pending_page"] = destination
    st.info("Upload a PDF, Word document or text file in the left sidebar to get started.")
elif page == "AI Chat":
    heading("💬 AI Research Chat", "Ask questions and explore your uploaded documents.")
    if not st.session_state.documents:
        st.info("Upload documents in the sidebar to start chatting.")
    elif not st.session_state.client:
        st.error("Gemini API key is missing.")
    else:
        if st.button("Clear conversation"):
            st.session_state.chat_history = []
            st.rerun()
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        question = st.chat_input("Ask anything about your sources...")
        if question:
            st.session_state.chat_history.append({"role":"user","content":question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Searching your sources..."):
                    try:
                        answer, sources = chat_with_sources(st.session_state.client, st.session_state.vector_store, question)
                        st.markdown(answer)
                        if sources:
                            with st.expander("📚 Sources used"):
                                for source in sources:
                                    st.markdown(f"**{source['source']}**")
                                    st.caption(source["text"][:500])
                        st.session_state.chat_history.append({"role":"assistant","content":answer})
                    except Exception as e:
                        st.error(f"Something went wrong: {e}")
elif page == "Audio Overview":
    heading("🎧 Audio Overview", "Turn your study material into a podcast-style listening experience.")
    if not st.session_state.documents:
        st.info("Upload documents first.")
    elif not st.session_state.client:
        st.error("Gemini API key is missing.")
    else:
        st.markdown('<div class="feature-card"><div class="feature-icon">🎙️</div><div class="feature-title">Turn reading into listening</div><div class="feature-description">Generate a conversational script from your uploaded material and convert it into audio.</div></div>', unsafe_allow_html=True)
        if st.button("✨ Generate Audio Overview", use_container_width=True):
            try:
                with st.spinner("Creating podcast script..."):
                    st.session_state.audio_script = generate_audio_script(st.session_state.client, material_text())
                with st.spinner("Generating audio..."):
                    st.session_state.audio_data = create_audio(st.session_state.audio_script).getvalue()
                st.success("Your audio overview is ready!")
            except Exception as e:
                st.error(f"Audio generation failed: {e}")
        if st.session_state.audio_script:
            st.subheader("Your podcast script")
            st.markdown(st.session_state.audio_script)
        if st.session_state.audio_data:
            st.subheader("Listen to your overview")
            st.audio(st.session_state.audio_data, format="audio/mp3")
            st.download_button("⬇️ Download Audio", st.session_state.audio_data, "mindnote_audio.mp3", "audio/mpeg", use_container_width=True)
elif page == "Study Tools":
    heading("✨ Smart Study Tools", "Transform your uploaded material into useful learning resources.")
    if not st.session_state.documents:
        st.info("Upload documents first to use the study tools.")
    elif not st.session_state.client:
        st.error("Gemini API key is missing.")
    else:
        kind = st.selectbox("Choose what you want to generate", ["Summary","Study Guide","Flashcards","Quiz"])
        descriptions = {
            "Summary":"Understand the main ideas and important concepts.",
            "Study Guide":"Get a detailed guide for your studies.",
            "Flashcards":"Practice important questions and answers.",
            "Quiz":"Test your understanding with multiple-choice questions."
        }
        st.info(descriptions[kind])
        if st.button("✨ Generate Study Material", use_container_width=True):
            try:
                with st.spinner(f"Generating your {kind.lower()}..."):
                    st.session_state.study_result = generate_study_material(st.session_state.client, material_text(), kind)
            except Exception as e:
                st.error(f"Generation failed: {e}")
        if st.session_state.study_result:
            st.subheader("Your generated material")
            st.markdown(st.session_state.study_result)
            st.download_button("⬇️ Download as Text", st.session_state.study_result, "mindnote_study_material.txt", "text/plain", use_container_width=True)
