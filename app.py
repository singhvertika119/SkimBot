import streamlit as st
import os
import re
from dotenv import load_dotenv
from google import genai
from youtube_transcript_api import YouTubeTranscriptApi

load_dotenv()

st.set_page_config(page_title="YouTube AI Assistant", layout="wide")

# Initialize Gemini API Client 
gemini_api_key = os.getenv("GEMINI_API_KEY")
gemini_client = genai.Client(api_key=gemini_api_key)

def extract_video_id(url):
    """Extracts the 11-character video ID from a YouTube URL."""
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    return match.group(1) if match else None

def get_transcript(video_url):
    """Fetches the official YouTube transcript/captions safely."""
    video_id = extract_video_id(video_url)
    if not video_id:
        return None 
    
    try:
        # Initialize and fetch the transcript object
        ytt_api = YouTubeTranscriptApi()
        fetched_transcript = ytt_api.fetch(video_id)
        
        # Convert the object back into a list of dictionaries
        transcript_list = fetched_transcript.to_raw_data()
        
        # Combine all the text pieces
        return " ".join([item['text'] for item in transcript_list])
    except Exception as e:
        print(f"Transcript Error: {e}")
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
        with st.spinner("Fetching transcript..."):
            transcript = get_transcript(video_url)
            
        # Display our friendly warning if the fetch failed
        if transcript is None:
            st.warning("⚠️ Could not retrieve a transcript for this video. It likely does not have closed captions enabled, or it may be age-restricted.")
        else:
            # Save the successful transcript to the session state
            st.session_state.transcript = transcript
            
            with st.spinner("Generating summary..."):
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