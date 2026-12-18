# 🧠 MindNote AI

An AI-powered notebook and research assistant inspired by NotebookLM.

## Features
- AI chat grounded in uploaded documents
- Podcast-style audio script and audio generation
- Summaries, study guides, flashcards and quizzes
- PDF, DOCX and TXT uploads
- Semantic search using Gemini embeddings and FAISS

## Run locally
1. Install Python 3.10 or newer.
2. Install dependencies: `pip install -r requirements.txt`
3. Create `.streamlit/secrets.toml` with:
   ```toml
   GEMINI_API_KEY = "YOUR_API_KEY"
   ```
4. Start: `streamlit run app.py`

Get a Gemini API key at https://aistudio.google.com/app/apikey.

## Deploy
Push this folder to a GitHub repository, then deploy `app.py` on
https://share.streamlit.io/. Add `GEMINI_API_KEY` in the app's Secrets settings.

## Notes
This is an MVP. Uploaded documents and vector indexes are held in the active
Streamlit session and are not permanent. Audio uses one generated voice (gTTS).
Never commit your API key or `.streamlit/secrets.toml` to GitHub.
