# Gaming60

Gaming60 is an automated pipeline that generates short-form gaming news videos from current RSS feeds.  
The system fetches the latest articles, selects the most interesting stories, generates a narration script using an LLM, produces voice narration locally, creates subtitles, and renders a final video ready for platforms like YouTube Shorts, Instagram Reels, or TikTok.

---

## Overview

The pipeline performs the following steps automatically:

1. Fetch gaming news articles from multiple RSS feeds
2. Filter and score articles based on recency and relevance
3. Use an LLM to generate a short-form news script
4. Generate narration using local macOS text-to-speech
5. Transcribe narration to subtitles using Whisper
6. Render a video with randomly selected background gameplay footage
7. Export a finished video with narration and subtitles

The goal is to automate the creation of **high-frequency short-form gaming news content**.

---

## Example Pipeline
RSS feeds
↓
Article filtering + ranking
↓
LLM script generation
↓
Local text-to-speech narration
↓
Whisper subtitle generation
↓
Video rendering with gameplay background
↓
Final social media ready video


---

## Project Structure
Gaming60
│
├── assets/ # Background gameplay clips
│
├── audio/
│ └── tts.py # Local narration generation
│
├── llm/
│ └── script_writer.py # LLM script generation
│
├── sources/
│ └── fetch_articles.py # RSS article ingestion
│
├── subtitles/
│ └── make_subtitles.py # Whisper subtitle generation
│
├── video/
│ └── render_video.py # Final video rendering
│
├── main.py # Pipeline entry point
├── requirements.txt
└── README.md


---

## Requirements

- Python 3.10+
- FFmpeg
- macOS (for built-in `say` TTS)

Install Python dependencies:

pip install -r requirements.txt


---

## Environment Variables

Create a `.env` file in the project root:
OPENAI_API_KEY=your_openai_key_here


This key is used for script generation.

---

## Running the Project

Run the full pipeline with:

python main.py


The program will:

1. Fetch the latest gaming news
2. Generate a narration script
3. Create audio narration
4. Generate subtitles
5. Render the final video

Finished videos are saved to:
output/


---

## Background Video System

The renderer automatically:

- Randomly selects a starting background video from `assets/`
- Plays clips sequentially if narration exceeds the clip length
- Avoids looping the same clip repeatedly

This creates more visually dynamic videos.

---

## Cost Optimization

The system minimizes LLM token usage by:

- Hardcoding the intro in Python
- Only sending article text to the model
- Limiting article length and count
- Generating concise scripts optimized for short-form video

---

## Future Improvements

Planned enhancements include:

- Automatic YouTube / TikTok uploading
- Multi-category news generation
- Vertical video rendering
- AI-generated thumbnails
- Scheduling and automation
- Better subtitle styling
- Background gameplay library expansion

---

## License

MIT License

---

## Author

Cameron Schlesinger

GitHub: https://github.com/TheCamburglar-dev
