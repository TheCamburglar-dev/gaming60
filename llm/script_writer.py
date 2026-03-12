import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def build_article_block(article, idx):
    body = article["article_text"][:1800]
    return f"""
ARTICLE {idx}
Title: {article['title']}
Published: {article['published']}
Link: {article['link']}
Source Feed: {article['source_feed']}
Feed Summary: {article['summary_text']}
Article Text:
{body}
""".strip()


def generate_package(articles):
    if len(articles) < 3:
        raise ValueError("Need at least 3 usable articles to generate a script.")

    article_blocks = "\n\n".join(
        build_article_block(article, i + 1) for i, article in enumerate(articles[:12])
    )

    prompt = f"""
You are writing a short-form gaming news recap.

Goal:
- Choose the 3 most genuinely interesting, important, or surprising gaming stories.
- Do NOT choose filler, shopping/deals, guides, or routine fluff.
- Read the article text, not just the headline.
- Pull out the concrete, exciting detail that would make someone care.
- Write for a fast, energetic short-form video.

Return ONLY valid JSON with this exact structure:

{{
  "video_title": "string",
  "hook": "string",
  "stories": [
    {{
      "title": "string",
      "why_it_matters": "string",
      "exciting_bit": "string",
      "source_url": "string"
    }},
    {{
      "title": "string",
      "why_it_matters": "string",
      "exciting_bit": "string",
      "source_url": "string"
    }},
    {{
      "title": "string",
      "why_it_matters": "string",
      "exciting_bit": "string",
      "source_url": "string"
    }}
  ],
  "script": "string",
  "caption": "string"
}}

Rules:
- Exactly 3 stories.
- Total script length: about 250 words.
- Make the script sound exciting but not fake or cringe.
- Script should sound good when spoken quickly.
- Do not mention article sources inside the spoken script.
- The script must be one continuous narration, no intro needed.
- Caption should be 1-2 short lines plus 3 source URLs.
- Prefer importance, than recency.
- If multiple articles overlap, choose only the strongest one.

Articles:
{article_blocks}
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt
    )

    text = response.output_text.strip()
    return json.loads(text)