import os
import subprocess


def generate_voice_local(script: str):
    os.makedirs("output", exist_ok=True)

    raw_aiff = "output/narration_raw.aiff"
    raw_wav = "output/narration_raw.wav"
    sped_wav = "output/narration_1x.wav"

    # Free built-in macOS speech
    subprocess.run(
        [
            "say",
            "-v", "Samantha",
            "-r", "220",
            "-o", raw_aiff,
            script
        ],
        check=True
    )

    # Convert to wav
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", raw_aiff,
            raw_wav
        ],
        check=True
    )

    # Speed to 1.5x
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", raw_wav,
            "-filter:a", "atempo=1",
            sped_wav
        ],
        check=True
    )

    return sped_wav