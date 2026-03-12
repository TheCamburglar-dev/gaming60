from sources.fetch_articles import fetch_articles
from llm.script_writer import generate_package
from audio.tts import generate_voice_local
from subtitles.make_subtitles import generate_subtitles
from video.render_video import render_video

INTRO_LINE = "Welcome to gaming news in 60 seconds. Here are the biggest gaming stories you need to know today."

def main():
    print("Fetching articles...")
    articles = fetch_articles()

    if len(articles) < 3:
        raise RuntimeError("Not enough usable articles found.")

    print("\nTop article candidates found:")
    for article in articles[:10]:
        print("-", article["title"])

    print("\nGenerating package from article text...")
    package = generate_package(articles)

    print("\nVIDEO TITLE:")
    print(package["video_title"])

    print("\nHOOK:")
    print(package["hook"])

    print("\nSELECTED STORIES:")
    for i, story in enumerate(package["stories"], start=1):
        print(f"{i}. {story['title']}")
        print(f"   Why it matters: {story['why_it_matters']}")
        print(f"   Exciting bit: {story['exciting_bit']}")
        print(f"   Source: {story['source_url']}")

    full_script = f"{INTRO_LINE} {package['script']}".strip()

    print("\nSCRIPT:\n")
    print(full_script)

    print("\nGenerating free local narration...")
    audio_path = generate_voice_local(full_script)

    print("Generating free local subtitles...")
    subtitle_path = generate_subtitles(audio_path)

    print("Rendering final video...")
    video_path = render_video(audio_path, subtitle_path)

    print("\nDONE")
    print("Saved video:", video_path)

    print("\nCAPTION:")
    print(package["caption"])


if __name__ == "__main__":
    main()