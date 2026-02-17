#!/usr/bin/env python3
"""
Example client for Whisper STT API
"""

import requests
import sys
import os

API_URL = "http://localhost:8000"

def check_health():
    """Check if the API is running"""
    try:
        response = requests.get(f"{API_URL}/health")
        response.raise_for_status()
        print("✓ API is healthy")
        print(response.json())
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ API is not responding: {e}")
        return False

def transcribe_audio(
    audio_file,
    model_size="base",
    language=None,
    response_format="verbose_json"
):
    """
    Transcribe an audio file

    Args:
        audio_file: Path to audio file
        model_size: Model size (tiny, base, small, medium, large)
        language: Language code (en, es, fr, etc.) or None for auto-detect
        response_format: text, json, or verbose_json
    """
    if not os.path.exists(audio_file):
        print(f"Error: File '{audio_file}' not found!")
        return None

    print(f"\nTranscribing: {audio_file}")
    print(f"Model: {model_size}")
    print(f"Language: {language or 'auto-detect'}")
    print(f"Format: {response_format}")
    print("-" * 60)

    try:
        with open(audio_file, 'rb') as f:
            files = {'file': (os.path.basename(audio_file), f)}
            data = {
                'model_size': model_size,
                'response_format': response_format
            }

            if language:
                data['language'] = language

            response = requests.post(
                f"{API_URL}/transcribe",
                files=files,
                data=data
            )
            response.raise_for_status()

            result = response.json()

            # Display results
            if response_format == "text":
                print("\nTranscription:")
                print(result['text'])

            elif response_format == "json":
                print("\nTranscription:")
                print(result['text'])
                print(f"\nLanguage: {result['language']}")
                print(f"Duration: {result['duration']}s")

            else:  # verbose_json
                print("\nTranscription:")
                print(result['text'])
                print(f"\nLanguage: {result['language']} (probability: {result['language_probability']})")
                print(f"Duration: {result['duration']}s")
                print(f"Model: {result['model']}")

                if result.get('segments'):
                    print("\nSegments:")
                    for seg in result['segments']:
                        print(f"  [{seg['start']}s -> {seg['end']}s] {seg['text']}")

            return result

    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 example_client.py <audio_file> [model_size] [language]")
        print("\nExamples:")
        print("  python3 example_client.py audio.mp3")
        print("  python3 example_client.py audio.mp3 small")
        print("  python3 example_client.py audio.mp3 base en")
        print("\nModel sizes: tiny, base, small, medium, large")
        print("Languages: en, es, fr, de, etc. (optional)")
        sys.exit(1)

    # Check health first
    if not check_health():
        print("\nMake sure the API is running:")
        print("  docker compose up -d")
        sys.exit(1)

    # Parse arguments
    audio_file = sys.argv[1]
    model_size = sys.argv[2] if len(sys.argv) > 2 else "base"
    language = sys.argv[3] if len(sys.argv) > 3 else None

    # Transcribe
    result = transcribe_audio(
        audio_file,
        model_size=model_size,
        language=language,
        response_format="verbose_json"
    )

    if result:
        print("\n✓ Transcription completed successfully!")
    else:
        print("\n✗ Transcription failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
