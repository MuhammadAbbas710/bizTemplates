"""Video Engine module for generating product demonstration videos."""

import io
import os
import numpy as np
import tempfile
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from moviepy.editor import (
    ImageClip, VideoClip, TextClip, CompositeVideoClip, concatenate_videoclips, AudioFileClip
)
from PIL import Image, ImageDraw, ImageFont
import logging

from utils import (
    get_theme_color,
    hex_to_rgb,
    rgb_to_hex,
    THEMES,
    DEFAULT_THEME
)

logger = logging.getLogger(__name__)


class VideoEngine:
    """Creates product demonstration videos using MoviePy."""

    def __init__(self, theme: str = "sage_green", duration: int = 10, resolution: str = "1080p"):
        self.theme = theme
        self.theme_colors = THEMES.get(theme, THEMES[DEFAULT_THEME])
        self.duration = duration  # seconds
        self.resolution = resolution  # 1080p = 1920x1080

    def create_video(
        self,
        product_name: str,
        product_description: str,
        product_metadata: Dict[str, Any],
        voice_audio: Optional[bytes] = None,
        output_format: str = "mp4"
    ) -> io.BytesIO:
        """
        Create a product demonstration video.

        Args:
            product_name: Name of the product
            product_description: Description of the product
            product_metadata: Metadata from blueprint
            voice_audio: Optional audio bytes for voiceover
            output_format: Video format (mp4, webm)

        Returns:
            BytesIO object containing the video file.
        """
        try:
            # Get theme colors
            theme_colors = THEMES.get(self.theme, THEMES[DEFAULT_THEME])
            primary_color = theme_colors["primary"]
            background_color = theme_colors["background"]
            text_color = theme_colors["text"]

            # Create video clips
            clips = []

            # 1. Intro slide
            intro_clip = self._create_intro_clip(
                product_name, product_description, primary_color, background_color, text_color
            )
            clips.append(intro_clip)

            # 2. Dashboard preview
            dashboard_clip = self._create_dashboard_preview_clip(
                product_name, product_description, primary_color, background_color, text_color
            )
            clips.append(dashboard_clip)

            # 3. Main functionality demo
            main_demo_clip = self._create_main_demo_clip(
                product_name, product_description, primary_color, background_color, text_color
            )
            clips.append(main_demo_clip)

            # 4. Feature showcase
            features_clip = self._create_features_showcase_clip(
                product_name, product_description, primary_color, background_color, text_color
            )
            clips.append(features_clip)

            # 5. Final presentation
            final_clip = self._create_final_presentation_clip(
                product_name, product_description, primary_color, background_color, text_color
            )
            clips.append(final_clip)

            # Concatenate all clips
            final_clip = concatenate_videoclips(clips, method="compose")

            # Trim to the requested duration
            final_clip = final_clip.subclip(0, min(self.duration, final_clip.duration))

            # Attach voiceover as the audio track (if provided)
            audio_path = None
            if voice_audio:
                audio_path = self._write_temp_audio(voice_audio)
                audio_clip = AudioFileClip(audio_path)
                audio_clip = audio_clip.subclip(0, min(audio_clip.duration, final_clip.duration))
                final_clip = final_clip.set_audio(audio_clip)

            # Write to file
            output_path = self._get_temp_file_path(output_format)
            final_clip.write_videofile(
                output_path,
                fps=24,
                codec="libx264",
                audio_codec="aac",
                threads=4,
                preset="fast",
                logger=None  # Suppress moviepy logging
            )

            # Read the video file
            with open(output_path, "rb") as f:
                video_bytes = f.read()

            # Clean up temp files
            os.unlink(output_path)
            if audio_path and os.path.exists(audio_path):
                os.unlink(audio_path)

            # Return bytes
            video_buffer = io.BytesIO(video_bytes)
            video_buffer.seek(0)
            return video_buffer

        except Exception as e:
            logger.error(f"Video generation failed: {e}")
            # Return empty video buffer as fallback
            empty_buffer = io.BytesIO()
            empty_buffer.seek(0)
            return empty_buffer

    def _get_temp_file_path(self, output_format: str) -> str:
        """Get temporary file path for video output."""
        import tempfile
        suffix = ".mp4" if output_format == "mp4" else ".webm"
        fd, path = tempfile.mkstemp(suffix=suffix)
        os.close(fd)
        return path

    def _write_temp_audio(self, voice_audio: bytes) -> str:
        """Write voiceover bytes to a temp .wav file and return its path."""
        fd, path = tempfile.mkstemp(suffix=".wav")
        with os.fdopen(fd, "wb") as f:
            f.write(voice_audio)
        return path

    def _add_diagonal_lines(self, img: Image.Image, color: str, spacing: int = 10, opacity: float = 0.1) -> None:
        """Draw a subtle diagonal line pattern onto the image."""
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        odraw = ImageDraw.Draw(overlay)
        r, g, b = hex_to_rgb(color)
        alpha = int(255 * opacity)
        w, h = img.size
        for x in range(-h, w, max(spacing, 1) * 8):
            odraw.line([(x, h), (x + h, 0)], fill=(r, g, b, alpha), width=2)
        img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))

    def _create_intro_clip(
        self,
        product_name: str,
        product_description: str,
        primary_color: str,
        background_color: str,
        text_color: str
    ) -> VideoClip:
        """Create intro slide with product name and description."""
        # Create background image
        width, height = 1920, 1080
        img = Image.new('RGB', (width, height), background_color)
        draw = ImageDraw.Draw(img)

        # Add diagonal lines pattern
        self._add_diagonal_lines(img, primary_color, 10, 0.1)

        # Add title
        try:
            font = ImageFont.truetype("arial.ttf", 80)
        except IOError:
            font = ImageFont.load_default()

        draw.text(
            (width // 2 - 400, height // 2 - 100),
            product_name,
            font=font,
            fill=text_color
        )

        # Add description
        draw.text(
            (width // 2 - 300, height // 2 + 50),
            product_description,
            font=font,
            fill=text_color
        )

        # Convert to clip
        clip = ImageClip(np.array(img))
        clip = clip.set_duration(0.5).set_fps(24)
        return clip

    def _create_dashboard_preview_clip(
        self,
        product_name: str,
        product_description: str,
        primary_color: str,
        background_color: str,
        text_color: str
    ) -> VideoClip:
        """Create dashboard preview clip."""
        width, height = 1920, 1080

        # Create background
        img = Image.new('RGB', (width, height), background_color)
        draw = ImageDraw.Draw(img)

        # Add title
        try:
            font = ImageFont.truetype("arial.ttf", 60)
        except IOError:
            font = ImageFont.load_default()

        draw.text(
            (50, 50),
            f"Dashboard: {product_name}",
            font=font,
            fill=text_color
        )

        # Add sample chart area
        draw.rectangle(
            [100, 100, width - 100, height - 100],
            fill="white",
            outline=primary_color
        )

        # Add sample data points
        for x in [200, 500, 800, 1100, 1400]:
            y = 150 + (x / width * (height - 200))
            draw.ellipse(
                [x - 5, y - 5, x + 5, y + 5],
                fill=primary_color
            )

        # Add title overlay
        clip = ImageClip(np.array(img))
        clip = clip.set_duration(2.0).set_fps(24)
        return clip

    def _create_main_demo_clip(
        self,
        product_name: str,
        product_description: str,
        primary_color: str,
        background_color: str,
        text_color: str
    ) -> VideoClip:
        """Create main functionality demo clip."""
        width, height = 1920, 1080

        # Create background
        img = Image.new('RGB', (width, height), background_color)
        draw = ImageDraw.Draw(img)

        # Add title
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except IOError:
            font = ImageFont.load_default()

        draw.text(
            (50, 50),
            f"Productivity: {product_name}",
            font=font,
            fill=text_color
        )

        # Add sample worksheet area
        draw.rectangle(
            [100, 100, width - 100, height - 100],
            fill="white",
            outline=primary_color
        )

        # Add sample data
        sample_data = [
            ["2024-01-15", "Subscription", "$49.99", "Active"],
            ["2024-02-20", "One-time", "$29.99", "Purchased"],
            ["2024-03-10", "Subscription", "$49.99", "Renewal"]
        ]

        for i, row in enumerate(sample_data):
            for j, cell in enumerate(row):
                x = 100 + (j * 200)
                y = 150 + (i * 30)
                draw.text(
                    (x, y),
                    cell,
                    font=font,
                    fill=text_color
                )

        # Add progress indicator
        draw.rectangle(
            [850, 50, 950, 80],
            fill=primary_color
        )

        # Add progress text
        draw.text(
            (860, 60),
            "Processing...",
            font=font,
            fill=text_color
        )

        clip = ImageClip(np.array(img))
        clip = clip.set_duration(3.0).set_fps(24)
        return clip

    def _create_features_showcase_clip(
        self,
        product_name: str,
        product_description: str,
        primary_color: str,
        background_color: str,
        text_color: str
    ) -> VideoClip:
        """Create features showcase clip."""
        width, height = 1920, 1080

        # Create background
        img = Image.new('RGB', (width, height), background_color)
        draw = ImageDraw.Draw(img)

        # Add title
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except IOError:
            font = ImageFont.load_default()

        draw.text(
            (50, 50),
            f"Features: {product_name}",
            font=font,
            fill=text_color
        )

        # Add feature icons
        features = [
            ("📊", "Charts"),
            ("📅", "Calendar"),
            ("📈", "Analytics"),
            ("💾", "Cloud Sync"),
            ("🔒", "Secure")
        ]

        for i, (icon, description) in enumerate(features):
            y = 100 + (i * 80)
            x = 100 + (i * 150)
            draw.text((x, y), icon, font=font, fill=text_color)
            draw.text((x + 80, y), description, font=font, fill=text_color)

        # Add product info
        draw.text(
            (50, 120),
            f"Product: {product_name}",
            font=font,
            fill=text_color
        )

        clip = ImageClip(np.array(img))
        clip = clip.set_duration(3.0).set_fps(24)
        return clip

    def _create_final_presentation_clip(
        self,
        product_name: str,
        product_description: str,
        primary_color: str,
        background_color: str,
        text_color: str
    ) -> VideoClip:
        """Create final presentation clip."""
        width, height = 1920, 1080

        # Create background
        img = Image.new('RGB', (width, height), background_color)
        draw = ImageDraw.Draw(img)

        # Add title
        try:
            font = ImageFont.truetype("arial.ttf", 60)
        except IOError:
            font = ImageFont.load_default()

        draw.text(
            (width // 2 - 200, height // 2 - 100),
            f"Transform Your Business",
            font=font,
            fill=text_color
        )

        # Add product name
        draw.text(
            (width // 2 - 150, height // 2 + 50),
            product_name,
            font=font,
            fill=text_color
        )

        # Add benefits
        benefits = [
            "🌟 Premium Quality",
            "🚀 Instant Delivery",
            "💰 100% Satisfaction",
            "✨ Easy to Use",
            "🎯 Perfect for Etsy"
        ]

        for i, benefit in enumerate(benefits):
            y = height // 2 + 150 + (i * 40)
            draw.text((width // 2 - 150, y), benefit, font=font, fill=text_color)

        # Add call to action
        draw.text(
            (width // 2 - 100, height - 100),
            "Buy Now & Transform Your Business!",
            font=font,
            fill=text_color
        )

        clip = ImageClip(np.array(img))
        clip = clip.set_duration(3.0).set_fps(24)
        return clip

    def _create_voiceover_clip(
        self,
        voice_audio: bytes,
        product_name: str,
        product_description: str
    ) -> VideoClip:
        """Create video with voiceover."""
        # Convert audio to clip
        # In a real implementation, we'd process the actual voice_audio bytes
        # For now, we'll create a placeholder
        temp_audio_path = "temp_audio.wav"
        with open(temp_audio_path, "wb") as f:
            f.write(voice_audio)
        audio_clip = AudioFileClip(temp_audio_path)

        # Create placeholder video
        width, height = 1920, 1080
        img = Image.new('RGB', (width, height), "white")
        draw = ImageDraw.Draw(img)

        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except IOError:
            font = ImageFont.load_default()

        draw.text(
            (width // 2 - 200, height // 2),
            f"Voiceover: {product_name}",
            font=font,
            fill="black"
        )

        clip = ImageClip(np.array(img))
        clip = clip.set_audio(audio_clip)
        clip = clip.set_duration(audio_clip.duration).set_fps(24)

        return clip

    def cleanup_temp_files(self) -> None:
        """Clean up any temporary files."""
        import os
        temp_files = ["temp_audio.wav"]
        for f in temp_files:
            if os.path.exists(f):
                os.unlink(f)


def create_video_from_metadata(
    product_name: str,
    product_description: str,
    product_metadata: Dict[str, Any],
    voice_audio: Optional[bytes] = None,
    duration: int = 10,
    output_format: str = "mp4"
) -> io.BytesIO:
    """Convenience function to create video from product metadata."""
    engine = VideoEngine(theme="sage_green", duration=duration, resolution="1080p")
    return engine.create_video(
        product_name,
        product_description,
        product_metadata,
        voice_audio=voice_audio,
        output_format=output_format
    )