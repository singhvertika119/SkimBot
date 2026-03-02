import streamlit as st
import yt_dlp
import whisper
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()


st.set_page_config(page_title="YouTube AI Assistant", layout="wide")
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)
@st.cache_resource
def load_model():
    return whisper.load_model("tiny")

model = load_model()



def download_audio(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'audio.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
        }],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def transcribe_audio():
    result = model.transcribe("audio.wav")
    return result["text"]

def summarize_text(text):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Summarize this YouTube transcript:\n{text}"
    )
    return response.text

def ask_question(question, transcript):
    response = client.models.generate_content(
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



st.title("🎥 YouTube AI Assistant")

video_url = st.text_input("Enter YouTube URL")

if st.button("Analyze Video"):
    with st.spinner("Downloading audio..."):
        download_audio(video_url)

    with st.spinner("Transcribing..."):
        transcript = transcribe_audio()
        st.session_state.transcript = transcript

    with st.spinner("Generating summary..."):
        summary = summarize_text(transcript)

    st.subheader("📌 Summary")
    st.write(summary)

if "transcript" in st.session_state:
    question = st.text_input("Ask a question about the video")

    if st.button("Get Answer"):
        answer = ask_question(question, st.session_state.transcript)
        st.subheader("💬 Answer")
        st.write(answer)