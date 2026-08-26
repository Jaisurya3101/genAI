import re
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

import google.generativeai as genai
import os

from youtube_transcript_api import YouTubeTranscriptApi

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

prompt = """please prepare the complete study notes from this video transcript in detail,
give diagrams and table as image, highlighting key points"""


def extract_transcript_details(youtube_video_url):
    try:
        if "youtube.com/watch?v=" in youtube_video_url:
            video_id = youtube_video_url.split("v=")[1].split("&")[0]

        elif "youtu.be/" in youtube_video_url:
            video_id = youtube_video_url.split("youtu.be/")[1].split("?")[0]

        else:
            raise ValueError("Invalid YouTube URL")

        api = YouTubeTranscriptApi()

        transcript = api.fetch(video_id)

        transcript_text = ""

        for text in transcript:
            transcript_text += " " + text.text

        return transcript_text

    except Exception as e:
        raise e


youtube_link = st.text_input(
    "Enter YouTube Video URL:",
    placeholder="https://www.youtube.com/watch?v=..."
)


def generate_gemini_context(transcript_text, prompt):
    model = genai.GenerativeModel("models/gemini-3.6-flash")

    response = model.generate_content(
        prompt + transcript_text
    )

    return response.text


if st.button("Get Detailed Notes"):

    transcript_text = extract_transcript_details(youtube_link)

    if transcript_text:

        summary = generate_gemini_context(
            transcript_text,
            prompt
        )

        st.markdown("## Detailed Notes:")

        st.markdown(summary)

        # Convert the generated notes into Markdown file
        markdown_file = summary

        # Download button
        st.download_button(
            label="Download Notes as Markdown",
            data=markdown_file,
            file_name="detailed_notes.md",
            mime="text/markdown"
        )