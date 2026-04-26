"""Layer 1a: Speech-to-Text transcription using Whisper."""

import json
import logging
import subprocess
import tempfile

from sqlalchemy.orm import Session

from app.models.video import Video, VideoTranscript

logger = logging.getLogger(__name__)


def extract_audio(video_path: str, output_path: str) -> str:
    """Extract audio from video using FFmpeg."""
    cmd = [
        "ffmpeg", "-i", video_path,
        "-vn", "-acodec", "pcm_s16le",
        "-ar", "16000", "-ac", "1",
        "-y", output_path,
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return output_path


def transcribe_audio(audio_path: str, model_name: str = "base") -> dict:
    """Transcribe audio using Whisper.

    Returns dict with keys: text, language, segments
    Each segment: {start, end, text}
    """
    try:
        import whisper

        model = whisper.load_model(model_name)
        result = model.transcribe(audio_path, verbose=False)
        segments = [
            {
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"].strip(),
            }
            for seg in result["segments"]
        ]
        return {
            "text": result["text"],
            "language": result.get("language", "en"),
            "segments": segments,
        }
    except ImportError:
        logger.warning("Whisper not available, using mock transcription")
        return _mock_transcription()


def _mock_transcription() -> dict:
    """Fallback mock transcription for development/testing."""
    segments = [
        {
            "start": 0.0, "end": 5.0,
            "text": "Welcome to this amazing video about growth hacking.",
        },
        {
            "start": 5.0, "end": 12.0,
            "text": "What if I told you that 90% of creators are doing it wrong?",
        },
        {
            "start": 12.0, "end": 20.0,
            "text": "The secret is not about creating more content, it's the RIGHT content.",
        },
        {
            "start": 20.0, "end": 28.0,
            "text": "I discovered this after losing everything and rebuilding from zero.",
        },
        {
            "start": 28.0, "end": 35.0,
            "text": "Here are the three steps that changed everything for me.",
        },
        {
            "start": 35.0, "end": 45.0,
            "text": "Step one: understand your audience deeply. Their fears and desires.",
        },
        {
            "start": 45.0, "end": 55.0,
            "text": "Step two: create emotional hooks. You have 1.5 seconds to grab attention.",
        },
        {
            "start": 55.0, "end": 65.0,
            "text": "Step three: optimize for retention. Every second must earn the next.",
        },
        {
            "start": 65.0, "end": 75.0,
            "text": "This took me from zero to one million followers in just six months.",
        },
        {
            "start": 75.0, "end": 85.0,
            "text": "The crazy part? Most people won't do this because it requires effort.",
        },
        {
            "start": 85.0, "end": 95.0,
            "text": "But if you're still watching, you're already different. Next level.",
        },
        {
            "start": 95.0, "end": 105.0,
            "text": "Drop a comment if you want me to break down each step in detail.",
        },
    ]
    full_text = " ".join(s["text"] for s in segments)
    return {"text": full_text, "language": "en", "segments": segments}


def process_transcription(db: Session, video: Video) -> VideoTranscript:
    """Full transcription pipeline: extract audio → transcribe → store."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmp_audio:
        try:
            extract_audio(video.file_path, tmp_audio.name)
            result = transcribe_audio(tmp_audio.name)
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("FFmpeg failed, using mock transcription")
            result = _mock_transcription()

    transcript = VideoTranscript(
        video_id=video.id,
        full_text=result["text"],
        language=result["language"],
        segments_json=json.dumps(result["segments"]),
    )
    db.add(transcript)
    db.commit()
    db.refresh(transcript)
    return transcript
