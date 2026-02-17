#!/usr/bin/env python3
"""
Simple Whisper transcription script
Usage: python3 transcribe.py <audio_file> [model_size] [language]
"""

import sys
import os
from faster_whisper import WhisperModel

def transcribe_audio(audio_file, model_size="base", language=None):
    """
    Transcribe audio file using Whisper

    Args:
        audio_file: Path to audio file
        model_size: Model size (tiny, base, small, medium, large)
        language: Language code (e.g., 'en', 'es', 'fr') or None for auto-detect
    """
    if not os.path.exists(audio_file):
        print(f"Error: File '{audio_file}' not found!")
        return

    print(f"Loading Whisper model: {model_size}")
    print(f"This may take a moment on first run (downloading model)...")

    # Initialize model
    # Use CPU with int8 for good balance of speed and accuracy
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    print(f"\nTranscribing: {audio_file}")
    print("=" * 60)

    # Transcribe
    segments, info = model.transcribe(
        audio_file,
        beam_size=5,
        language=language
    )

    print(f"Detected language: {info.language} (probability: {info.language_probability:.2f})")
    print("=" * 60)
    print()

    # Print results
    full_text = []
    for segment in segments:
        timestamp = f"[{segment.start:.2f}s -> {segment.end:.2f}s]"
        print(f"{timestamp} {segment.text}")
        full_text.append(segment.text)

    print("\n" + "=" * 60)
    print("FULL TRANSCRIPTION:")
    print("=" * 60)
    print(" ".join(full_text))

    # Save to output file
    output_file = os.path.join("/app/output",
                               os.path.splitext(os.path.basename(audio_file))[0] + ".txt")
    with open(output_file, "w") as f:
        f.write(" ".join(full_text))

    print(f"\n✓ Transcription saved to: {output_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 transcribe.py <audio_file> [model_size] [language]")
        print("\nModel sizes: tiny, base, small, medium, large")
        print("Language: en, es, fr, de, etc. (optional, auto-detected if not specified)")
        print("\nExample:")
        print("  python3 transcribe.py /app/input/audio.mp3")
        print("  python3 transcribe.py /app/input/audio.mp3 small en")
        sys.exit(1)

    audio_file = sys.argv[1]
    model_size = sys.argv[2] if len(sys.argv) > 2 else "base"
    language = sys.argv[3] if len(sys.argv) > 3 else None

    transcribe_audio(audio_file, model_size, language)
