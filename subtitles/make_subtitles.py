import os
from faster_whisper import WhisperModel


def format_timestamp(seconds: float) -> str:
    milliseconds = int((seconds % 1) * 1000)
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"


def write_srt(segments, path: str):
    with open(path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, start=1):
            start = format_timestamp(seg.start)
            end = format_timestamp(seg.end)
            text = seg.text.strip()
            f.write(f"{i}\n{start} --> {end}\n{text}\n\n")


def generate_subtitles(audio_path: str):
    os.makedirs("output", exist_ok=True)

    # "small" is a good free compromise on CPU.
    # If it is too slow, use "base". If you want better quality, use "medium".
    model = WhisperModel("small", compute_type="int8")
    segments, info = model.transcribe(audio_path, beam_size=5)

    segments = list(segments)

    srt_path = "output/subtitles.srt"
    write_srt(segments, srt_path)

    return srt_path