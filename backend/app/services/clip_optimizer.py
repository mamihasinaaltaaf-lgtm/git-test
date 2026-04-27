"""Layer 4: Optimization Engine — platform adaptation, FFmpeg processing."""

import logging
import os
import subprocess

logger = logging.getLogger(__name__)

PLATFORM_SPECS = {
    "tiktok": {
        "max_duration": 60,
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "fps": 30,
        "max_file_size_mb": 287,
        "subtitle_style": "word_highlight",
    },
    "instagram_reels": {
        "max_duration": 90,
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "fps": 30,
        "max_file_size_mb": 250,
        "subtitle_style": "standard",
    },
    "youtube_shorts": {
        "max_duration": 60,
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "fps": 30,
        "max_file_size_mb": 256,
        "subtitle_style": "standard",
    },
}


def extract_clip(
    video_path: str,
    start_time: float,
    end_time: float,
    output_path: str,
) -> str:
    """Extract a clip from video using FFmpeg."""
    duration = end_time - start_time
    cmd = [
        "ffmpeg", "-i", video_path,
        "-ss", str(start_time),
        "-t", str(duration),
        "-c:v", "libx264",
        "-c:a", "aac",
        "-y", output_path,
    ]
    try:
        subprocess.run(cmd, capture_output=True, check=True, timeout=300)
        return output_path
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        logger.error(f"FFmpeg clip extraction failed: {e}")
        raise


def convert_to_portrait(input_path: str, output_path: str) -> str:
    """Convert video to 9:16 portrait format using smart cropping."""
    cmd = [
        "ffmpeg", "-i", input_path,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
        "-c:v", "libx264", "-preset", "fast",
        "-c:a", "aac",
        "-y", output_path,
    ]
    try:
        subprocess.run(cmd, capture_output=True, check=True, timeout=300)
        return output_path
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        logger.error(f"Portrait conversion failed: {e}")
        raise


def add_subtitles(
    video_path: str,
    srt_path: str,
    output_path: str,
    style: str = "standard",
) -> str:
    """Burn subtitles into video using FFmpeg."""
    if style == "word_highlight":
        subtitle_filter = (
            f"subtitles={srt_path}:force_style="
            "'FontName=Arial,FontSize=24,PrimaryColour=&HFFFFFF,"
            "OutlineColour=&H000000,Outline=2,Bold=1,Alignment=2'"
        )
    else:
        subtitle_filter = (
            f"subtitles={srt_path}:force_style="
            "'FontName=Arial,FontSize=20,PrimaryColour=&HFFFFFF,"
            "OutlineColour=&H000000,Outline=1,Alignment=2'"
        )

    cmd = [
        "ffmpeg", "-i", video_path,
        "-vf", subtitle_filter,
        "-c:v", "libx264", "-preset", "fast",
        "-c:a", "copy",
        "-y", output_path,
    ]
    try:
        subprocess.run(cmd, capture_output=True, check=True, timeout=300)
        return output_path
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        logger.error(f"Subtitle burning failed: {e}")
        raise


def generate_srt(segments: list[dict], start_offset: float = 0) -> str:
    """Generate SRT subtitle file content from transcript segments."""
    srt_lines = []
    for i, seg in enumerate(segments, 1):
        start = _format_timestamp(seg["start"] - start_offset)
        end = _format_timestamp(seg["end"] - start_offset)
        text = seg["text"]
        srt_lines.append(f"{i}")
        srt_lines.append(f"{start} --> {end}")
        srt_lines.append(text)
        srt_lines.append("")
    return "\n".join(srt_lines)


def _format_timestamp(seconds: float) -> str:
    """Convert seconds to SRT timestamp format (HH:MM:SS,mmm)."""
    if seconds < 0:
        seconds = 0
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def optimize_for_platform(
    video_path: str,
    platform: str,
    output_dir: str,
    clip_id: int,
    transcript_segments: list[dict] | None = None,
) -> str:
    """Full optimization pipeline for a specific platform."""
    specs = PLATFORM_SPECS.get(platform, PLATFORM_SPECS["tiktok"])
    os.makedirs(output_dir, exist_ok=True)

    output_filename = f"clip_{clip_id}_{platform}.mp4"
    output_path = os.path.join(output_dir, output_filename)

    # Step 1: Convert to portrait format
    portrait_path = os.path.join(output_dir, f"clip_{clip_id}_portrait_tmp.mp4")
    try:
        convert_to_portrait(video_path, portrait_path)
    except Exception:
        logger.warning("Portrait conversion failed, using original")
        portrait_path = video_path

    # Step 2: Add subtitles if transcript available
    if transcript_segments:
        srt_content = generate_srt(transcript_segments)
        srt_path = os.path.join(output_dir, f"clip_{clip_id}.srt")
        with open(srt_path, "w") as f:
            f.write(srt_content)

        try:
            add_subtitles(portrait_path, srt_path, output_path, specs["subtitle_style"])
        except Exception:
            logger.warning("Subtitle addition failed, using without subtitles")
            if portrait_path != output_path:
                os.rename(portrait_path, output_path)
    else:
        if portrait_path != output_path:
            os.rename(portrait_path, output_path)

    # Cleanup temp files
    if os.path.exists(portrait_path) and portrait_path != output_path:
        try:
            os.remove(portrait_path)
        except OSError:
            pass

    return output_path


def get_video_duration(video_path: str) -> float:
    """Get video duration using FFprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path,
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
        return 0.0
