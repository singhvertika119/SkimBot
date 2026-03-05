# 🎥 SkimBot: YouTube AI Assistant

[![Live Demo](https://img.shields.io/badge/Live_Demo-Test_it_Here-success?style=for-the-badge)](https://skimbot.onrender.com)

SkimBot is a lightweight, AI-powered web application that instantly fetches YouTube video transcripts, generates structured summaries, and allows you to chat directly with the video content. 

Built to bypass YouTube's aggressive anti-bot protections (datacenter blocks and JavaScript challenges), SkimBot offloads transcript extraction to a dedicated API and leverages Google's Gemini 2.5 Flash for AI analysis.


## ✨ Features

* **Instant Summaries:** Generates comprehensive summaries of YouTube videos in seconds.
* **Interactive Q&A:** Chat directly with the video. Ask specific questions and get answers grounded strictly in the video's transcript.
* **Anti-Bot Resilient:** Uses the Supadata API to securely fetch transcripts, completely bypassing YouTube's IP blocks and CAPTCHAs.
* **Ultra-Lightweight:** No heavy local models (like Whisper or PyTorch) required. The entire app runs on a minimal Python footprint.
* **Docker Ready:** Fully containerized for instant deployment on any cloud provider.

## 🛠️ Tech Stack

* **Frontend:** [Streamlit](https://streamlit.io/)
* **AI Model:** [Google Gemini API](https://ai.google.dev/) (gemini-2.5-flash)
* **Data Extraction:** [Supadata API](https://supadata.ai/)
* **Deployment:** Docker, Render

## 🚀 Architecture

1.  **Input:** The user provides a YouTube URL via the Streamlit UI.
2.  **Extraction:** The backend sends the URL to the Supadata API, which handles proxy rotation and securely extracts the raw text transcript.
3.  **Analysis:** The transcript is passed to the Google Gemini API with specific prompting to generate a summary.
4.  **Interaction:** The transcript is stored in the session state, allowing the user to seamlessly query the Gemini model for specific answers based on the video's context.

<img width="1900" height="1000" alt="Screenshot 2026-03-05 162625" src="https://github.com/user-attachments/assets/4609eb32-e420-41d4-b211-6758e33f9e42" />
<img width="1900" height="1000" alt="Screenshot 2026-03-05 162646" src="https://github.com/user-attachments/assets/023bcd94-b3ab-4ac6-8105-98fc8c15d8be" />

