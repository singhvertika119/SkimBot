import streamlit as st
import yt_dlp
import os
from dotenv import load_dotenv
from google import genai
from groq import Groq

load_dotenv()

st.set_page_config(page_title="YouTube AI Assistant", layout="wide")

gemini_api_key = os.getenv("GEMINI_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")

gemini_client = genai.Client(api_key=gemini_api_key)
groq_client = Groq(api_key=groq_api_key)

def download_audio(url):
    ydl_opts = {
        'format': 'ba/b', # Best audio, fallback to best overall video/audio combo
        'outtmpl': 'audio.%(ext)s',
        'cookiefile': 'cookies.txt',
        # Disguise the request as a Smart TV to bypass strict web format blocks
        'extractor_args': {'youtube': {'player_client': ['tv', 'default']}},
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
        }],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return "audio.mp3"

def transcribe_audio(file_path):
  
    with open(file_path, "rb") as file:
        transcription = groq_client.audio.transcriptions.create(
            file=(file_path, file.read()),
            model="whisper-large-v3", 
            response_format="text"
        )
    return transcription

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
        audio_file = "audio.mp3"
        
        try:
            with st.spinner("Downloading audio..."):
                audio_file = download_audio(video_url)

            with st.spinner("Transcribing via Groq..."):
                transcript = transcribe_audio(audio_file)
                st.session_state.transcript = transcript

            with st.spinner("Generating summary via Gemini..."):
                summary = summarize_text(transcript)

            st.subheader("📌 Summary")
            st.write(summary)
            
        except Exception as e:
            st.error(f"An error occurred: {e}")
            
        finally:
            
            if os.path.exists(audio_file):
                os.remove(audio_file)

if "transcript" in st.session_state:
    st.divider()
    question = st.text_input("Ask a question about the video")

    if st.button("Get Answer"):
        if question:
            with st.spinner("Thinking..."):
                answer = ask_question(question, st.session_state.transcript)
            st.subheader("💬 Answer")
            st.write(answer)