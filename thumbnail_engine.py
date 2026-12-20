"""Thumbnail Engine module for generating Etsy product thumbnails."""

import io
import zipfile
import logging
from typing import List, Tuple, Dict, Any

from PIL import Image, ImageDraw, ImageFont
import os

logger = logging.getLogger(__name__)

# Default font paths (will fall back to PIL default)
DEFAULT_FONT = None

try:
    DEFAULT_FONT = ImageFont.truetype("arial.ttf", 24)
except (IOError, OSError):
    pass


class ThumbnailEngine:
    """Creates Etsy-style product thumbnails using Pillow."""

    def __init__(self, theme: str = "sage_green", size: Tuple[int, int] = (2000, 1500)):
        self.theme = theme
        # Theme colors (hex format)
        self.colors = {
            "primary": "#8FA998",
            "background": "#F5F9F2",
            "text": "#2E3B2F",
        }
        if theme in ["navy_blue", "rose_gold", "midnight_black"]:
            # Override with alternate theme colors
            self.colors = {
                "navy_blue": {"primary": "#0A2740", "background": "#E6F0FA", "text": "#FFFFFF"},
                "rose_gold": {"primary": "#B76E79", "background": "#FFF0F5", "text": "#2D1B20"},
                "midnight_black": {"primary": "#1A1A2E", "background": "#16213E", "text": "#F1F1F1"},
            }.get(theme, self.colors)

        self.size = size

    def generate_thumbnails(
        self,
        product_name: str,
        product_description: str,
        product_metadata: Dict[str, Any],
        theme: str = "sage_green"
    ) -> List[io.BytesIO]:
        """
        Generate 10 Etsy product thumbnails.

        Args:
            product_name: Name of the product
            product_description: Description of the product
            product_metadata: Metadata from blueprint
            theme: Color theme

        Returns:
            List of thumbnail byte streams (PNG format)
        """
        thumbnails = []

        # Ensure colors are applied
        colors = self._get_theme_colors(theme)

        # 1. Main product hero thumbnail
        thumbnails.append(self._create_hero_thumbnail(
            product_name, product_description, colors
        ))

        # 2. Dashboard preview
        thumbnails.append(self._create_dashboard_preview(
            product_name, product_description, colors
        ))

        # 3. Worksheet overview
        thumbnails.append(self._create_worksheet_overview(
            product_name, product_description, colors
        ))

        # 4. Features and benefits
        thumbnails.append(self._create_features_benefits(
            product_name, product_description, colors
        ))

        # 5. Charts and automation preview
        thumbnails.append(self._create_charts_preview(
            product_name, product_description, colors
        ))

        # 6. Monthly/yearly tracking preview
        thumbnails.append(self._create_tracking_preview(
            product_name, product_description, colors
        ))

        # 7. Customization and functionality
        thumbnails.append(self._create_customization(
            product_name, product_description, colors
        ))

        # 8. What's included in the package
        thumbnails.append(self._create_package_inclusion(
            product_name, product_description, colors
        ))

        # 9. Compatibility and ease of use
        thumbnails.append(self._create_compatibility(
            product_name, product_description, colors
        ))

        # 10. Final product benefits and sales presentation
        thumbnails.append(self._create_final_benefits(
            product_name, product_description, colors
        ))

        return thumbnails

    def _get_theme_colors(self, theme: str) -> Dict[str, str]:
        """Get theme colors."""
        themes = {
            "sage_green": {"primary": "#8FA998", "background": "#F5F9F2", "text": "#2E3B2F"},
            "navy_blue": {"primary": "#0A2740", "background": "#E6F0FA", "text": "#FFFFFF"},
            "rose_gold": {"primary": "#B76E79", "background": "#FFF0F5", "text": "#2D1B20"},
            "midnight_black": {"primary": "#1A1A2E", "background": "#16213E", "text": "#F1F1F1"},
        }
        return themes.get(theme, themes["sage_green"])

    def _create_hero_thumbnail(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create main product hero thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw background pattern
        self._draw_background_pattern(img, draw, colors["primary"])

        # Draw title
        draw.text(
            (100, 100),
            product_name[:50],
            fill=colors["text"]
        )

        # Draw description
        draw.text(
            (100, 160),
            product_description[:50],
            fill=colors["text"]
        )

        # Draw a simple product icon
        draw.ellipse([self.size[0] - 150, 100, self.size[0] - 50, 300], outline=colors["primary"], width=3)

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_dashboard_preview(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create dashboard preview thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Dashboard: {product_name[:30]}", fill="white")

        # Draw chart area
        draw.rectangle([100, 150, self.size[0]-100, self.size[1]-100], outline=colors["primary"])
        for i in range(5):
            draw.line([(100, 200 + i*80), (self.size[0]-100, 200 + i*80)], fill=colors["primary"], width=1)

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_worksheet_overview(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create worksheet overview thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Worksheet Overview: {product_name[:30]}", fill="white")

        # Draw sample data table
        draw.rectangle([100, 150, self.size[0]-100, self.size[1]-100], fill="white", outline=colors["primary"])
        draw.text((120, 180), "Columns: Product, Category, Amount", fill=colors["text"])
        draw.text((120, 220), "Sample data rows...", fill=colors["text"])

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_features_benefits(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create features and benefits thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Features: {product_name[:30]}", fill="white")

        # Draw features list
        features = ["• Budget Tracking", "• Habit Tracker", "• Goal Setting", "• Calendar View"]
        for i, feature in enumerate(features):
            draw.text((100, 180 + i*40), feature, fill=colors["text"])

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_charts_preview(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create charts and automation preview thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Charts: {product_name[:30]}", fill="white")

        # Draw chart area
        draw.rectangle([100, 150, self.size[0]-100, self.size[1]-100], fill="white", outline=colors["primary"])
        for i in range(5):
            draw.line([(100, 200 + i*80), (self.size[0]-100, 200 + i*80)], fill=colors["primary"], width=1)

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_tracking_preview(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create monthly/yearly tracking preview thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Tracking: {product_name[:30]}", fill="white")

        # Draw tracking chart area
        draw.rectangle([100, 150, self.size[0]-100, self.size[1]-100], fill="white", outline=colors["primary"])
        for i in range(5):
            draw.line([(100, 200 + i*80), (self.size[0]-100, 200 + i*80)], fill=colors["primary"], width=1)

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_customization(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create customization and functionality thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Customization: {product_name[:30]}", fill="white")

        # Draw customization options
        options = ["• Theme Selection", "• Data Validation", "• Conditional Formatting", "• Dashboards"]
        for i, option in enumerate(options):
            draw.text((100, 180 + i*40), option, fill=colors["text"])

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_package_inclusion(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create what's included in the package thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Package Includes: {product_name[:30]}", fill="white")

        # Draw package items
        items = ["• Excel Workbook (.xlsx)", "• 10 Thumbnails (.png)", "• Video (.mp4)", "• Guide (.pdf)"]
        for i, item in enumerate(items):
            draw.text((100, 180 + i*40), item, fill=colors["text"])

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_compatibility(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create compatibility and ease of use thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Compatibility: {product_name[:30]}", fill="white")

        # Draw compatibility info
        compat = ["• Works with Excel 2016+", "• Cross-platform", "• Easy to use"]
        for i, item in enumerate(compat):
            draw.text((100, 180 + i*40), item, fill=colors["text"])

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _create_final_benefits(
        self,
        product_name: str,
        product_description: str,
        colors: Dict[str, str]
    ) -> io.BytesIO:
        """Create final product benefits and sales presentation thumbnail."""
        img = Image.new('RGB', self.size, colors["background"])
        draw = ImageDraw.Draw(img)

        # Draw header
        draw.rectangle([0, 0, self.size[0], 120], fill=colors["primary"])
        draw.text((100, 40), f"Final Product: {product_name[:30]}", fill="white")

        # Draw benefits
        benefits = ["• Premium Quality", "• Instant Delivery", "• 100% Satisfaction"]
        for i, benefit in enumerate(benefits):
            draw.text((100, 180 + i*40), benefit, fill=colors["text"])

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer

    def _draw_background_pattern(self, img: Image, draw: ImageDraw.Draw, color: str) -> None:
        """Draw a subtle background pattern."""
        w, h = img.size
        for i in range(0, w, 20):
            draw.line([(i, 0), (i + 10, h)], fill=color, width=1)

    def generate_zip_package(self, thumbnails: List[io.BytesIO]) -> io.BytesIO:
        """Generate a ZIP package containing all thumbnails."""
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for i, thumb in enumerate(thumbnails):
                filename = f"thumbnail_{i+1}.png"
                zipf.writestr(filename, thumb.getvalue())
        buffer.seek(0)
        return buffer
