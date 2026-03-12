import os
import cv2
import textwrap
import subprocess
import datetime
import random


def parse_srt_time(ts: str) -> float:
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def load_srt(subtitle_path: str):
    with open(subtitle_path, "r", encoding="utf-8") as f:
        content = f.read().strip()

    blocks = content.split("\n\n")
    subtitles = []

    for block in blocks:
        lines = block.strip().splitlines()
        if len(lines) < 3:
            continue

        time_line = lines[1]
        text = " ".join(line.strip() for line in lines[2:])

        start_str, end_str = time_line.split(" --> ")
        start = parse_srt_time(start_str.strip())
        end = parse_srt_time(end_str.strip())

        subtitles.append({
            "start": start,
            "end": end,
            "text": text
        })

    return subtitles


def get_active_subtitle(subtitles, t: float):
    for sub in subtitles:
        if sub["start"] <= t <= sub["end"]:
            return sub["text"]
    return ""


def draw_subtitle(frame, text):
    if not text:
        return frame

    height, width = frame.shape[:2]

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = max(width / 1400, 0.7)
    thickness = 2

    max_chars = max(18, int(width / 22))
    lines = textwrap.wrap(text, width=max_chars)

    line_height = int(38 * font_scale)
    total_height = line_height * len(lines)

    y = height - 80 - total_height

    for line in lines:
        text_size = cv2.getTextSize(line, font, font_scale, thickness)[0]
        text_width = text_size[0]
        x = (width - text_width) // 2

        cv2.putText(
            frame, line, (x, y),
            font, font_scale, (0, 0, 0), thickness + 4, cv2.LINE_AA
        )
        cv2.putText(
            frame, line, (x, y),
            font, font_scale, (255, 255, 255), thickness, cv2.LINE_AA
        )

        y += line_height

    return frame


def get_background_videos(assets_dir="assets"):
    supported = (".mp4", ".mov", ".m4v")
    videos = [
        os.path.join(assets_dir, f)
        for f in os.listdir(assets_dir)
        if f.lower().endswith(supported)
    ]
    videos.sort()

    if not videos:
        raise FileNotFoundError("No background videos found in assets/")

    return videos


def build_video_order(videos):
    start_idx = random.randrange(len(videos))
    return videos[start_idx:] + videos[:start_idx]


def render_video(audio_path: str, subtitle_path: str):
    os.makedirs("output", exist_ok=True)

    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Missing audio file: {audio_path}")
    if not os.path.exists(subtitle_path):
        raise FileNotFoundError(f"Missing subtitle file: {subtitle_path}")

    subtitles = load_srt(subtitle_path)
    background_videos = get_background_videos("assets")
    ordered_videos = build_video_order(background_videos)

    print("Background order:")
    for path in ordered_videos:
        print("-", os.path.basename(path))

    date_str = str(datetime.date.today())
    temp_video = f"output/temp_burned_{date_str}.mp4"
    final_video = f"output/gaming_news_{date_str}.mp4"

    # Get audio duration
    probe = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path
        ],
        capture_output=True,
        text=True,
        check=True
    )
    audio_duration = float(probe.stdout.strip())

    # Use first video to determine output size/fps
    first_cap = cv2.VideoCapture(ordered_videos[0])
    if not first_cap.isOpened():
        raise RuntimeError(f"Could not open video: {ordered_videos[0]}")

    fps = first_cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30

    width = int(first_cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(first_cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    first_cap.release()

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(temp_video, fourcc, fps, (width, height))

    total_frames_needed = int(audio_duration * fps)
    frames_written = 0
    video_index = 0

    while frames_written < total_frames_needed:
        current_video = ordered_videos[video_index % len(ordered_videos)]
        cap = cv2.VideoCapture(current_video)

        if not cap.isOpened():
            raise RuntimeError(f"Could not open video: {current_video}")

        print(f"Using background clip: {os.path.basename(current_video)}")

        while frames_written < total_frames_needed:
            ret, frame = cap.read()
            if not ret:
                break

            # Resize if one asset differs slightly
            if frame.shape[1] != width or frame.shape[0] != height:
                frame = cv2.resize(frame, (width, height))

            t = frames_written / fps
            subtitle_text = get_active_subtitle(subtitles, t)
            frame = draw_subtitle(frame, subtitle_text)
            writer.write(frame)

            frames_written += 1

        cap.release()
        video_index += 1

    writer.release()

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", temp_video,
            "-i", audio_path,
            "-c:v", "libx264",
            "-c:a", "aac",
            "-shortest",
            final_video
        ],
        check=True
    )

    return final_video