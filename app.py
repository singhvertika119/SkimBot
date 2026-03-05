import streamlit as st
import os
import requests
from dotenv import load_dotenv
from google import genai

load_dotenv()

st.set_page_config(page_title="YouTube AI Assistant", layout="wide")

# Initialize API Clients 
gemini_api_key = os.getenv("GEMINI_API_KEY")
supadata_api_key = os.getenv("SUPADATA_API_KEY")

gemini_client = genai.Client(api_key=gemini_api_key)

def get_transcript(video_url):
    """Fetches the YouTube transcript using the Supadata API to bypass blocks."""
    if not video_url:
        return None 
    
    if not supadata_api_key:
        st.error("Missing Supadata API Key!")
        return None

    try:
        url = "https://api.supadata.ai/v1/transcript"
        headers = {
            "x-api-key": supadata_api_key
        }
        params = {
            "url": video_url,
            "text": "true" 
        }
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status() # Check for HTTP errors
        
        data = response.json()
        return data.get("content")
        
    except Exception as e:
        print(f"Supadata API Error: {e}")
        return None

def summarize_text(text):
    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Summarize this YouTube transcript:\n{text}"
    )
    return response.text

def ask_question(question, transcript):
    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
        Answer this question strictly from the transcript.

        Transcript:
        {transcript}

        Question:
        {question}
        """
    )
    return response.text

st.title("🎥 SkimBot")

video_url = st.text_input("Enter YouTube URL")

if st.button("Analyze Video"):
    if not video_url:
        st.warning("Please enter a YouTube URL first.")
    else:
        with st.spinner("Fetching transcript via Supadata..."):
            transcript = get_transcript(video_url)
            
        if not transcript:
            st.warning("⚠️ Could not retrieve a transcript. Check your API key or try another video.")
        else:
            st.session_state.transcript = transcript
            
            with st.spinner("Generating summary via Gemini..."):
                summary = summarize_text(transcript)

            st.subheader("📌 Summary")
            st.write(summary)

if "transcript" in st.session_state:
    st.divider()
    st.subheader("💬 Chat with the Video")
    question = st.text_input("Ask a question about the video:")

    if st.button("Get Answer"):
        if question:
            with st.spinner("Thinking..."):
                answer = ask_question(question, st.session_state.transcript)
            st.write(answer)
        else:
            st.warning("Please enter a question.")