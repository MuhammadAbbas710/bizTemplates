"""Preview Engine module for rendering workbook and thumbnail previews."""

import io
import base64
from typing import Any, Dict, List, Optional, Tuple

from utils import (
    get_theme_color,
    THEMES,
    DEFAULT_THEME
)
import logging

logger = logging.getLogger(__name__)


class PreviewEngine:
    """Renders workbook and thumbnail previews for Streamlit display."""

    def __init__(self, theme: str = "sage_green"):
        self.theme = theme
        self.theme_colors = THEMES.get(theme, THEMES[DEFAULT_THEME])

    def show_workbook_preview(
        self,
        workbook: Any,
        title: str = "Workbook Preview",
        max_columns: int = 10,
        max_rows: int = 20
    ) -> Dict[str, Any]:
        """
        Render workbook preview data for Streamlit display.

        Args:
            workbook: OpenPyXL workbook object or dict data
            title: Preview title
            max_columns: Maximum columns to show
            max_rows: Maximum rows to show

        Returns:
            Dictionary with preview data including tables and charts info.
        """
        try:
            preview_data = {
                "title": title,
                "sheets": [],
                "summary": {},
                "kpi_highlights": []
            }

            # Get worksheet names
            sheet_names = workbook.sheetnames if hasattr(workbook, 'sheetnames') else list(workbook.keys()) if isinstance(workbook, dict) else []

            for sheet_name in sheet_names:
                sheet_data = {
                    "name": sheet_name,
                    "headers": [],
                    "rows": [],
                    "charts": []
                }

                if hasattr(workbook, 'worksheets'):
                    # It's an openpyxl workbook
                    ws = workbook[sheet_name]
                    # Get header row (row 3 based on our convention)
                    for col in range(1, min(max_columns + 1, ws.max_column + 1)):
                        cell_value = ws.cell(row=3, column=col).value
                        if cell_value is not None:
                            sheet_data["headers"].append(str(cell_value))

                    # Get data rows (starting from row 4)
                    for row in range(4, min(max_rows + 4, ws.max_row + 1)):
                        row_data = []
                        for col in range(1, min(max_columns + 1, ws.max_column + 1)):
                            cell_value = ws.cell(row=row, column=col).value
                            if cell_value is not None:
                                row_data.append(str(cell_value))
                            else:
                                row_data.append("")
                        if any(cell != "" for cell in row_data):
                            sheet_data["rows"].append(row_data)

                elif isinstance(workbook, dict):
                    # It's a dict structure
                    sheet_content = workbook.get(sheet_name, {})
                    sheet_data["headers"] = sheet_content.get("headers", [])
                    sheet_data["rows"] = sheet_content.get("rows", [])

                if sheet_data["headers"] or sheet_data["rows"]:
                    preview_data["sheets"].append(sheet_data)

            # Add summary info
            total_rows = 0
            for sheet in preview_data["sheets"]:
                total_rows += len(sheet.get("rows", []))

            preview_data["summary"] = {
                "total_sheets": len(preview_data["sheets"]),
                "total_rows": total_rows,
                "total_columns": max(
                    len(sheet.get("headers", [])) for sheet in preview_data["sheets"]
                ) if preview_data["sheets"] else 0
            }

            return preview_data

        except Exception as e:
            logger.error(f"Workbook preview generation failed: {e}")
            return {"title": title, "error": str(e)}

    def show_thumbnails_preview(
        self,
        thumbnails: List[io.BytesIO],
        titles: List[str] = None,
        show_download_buttons: bool = True
    ) -> Dict[str, Any]:
        """
        Render thumbnail preview data for Streamlit display.

        Args:
            thumbnails: List of thumbnail byte streams
            titles: Optional list of thumbnail titles
            show_download_buttons: Whether to include download buttons

        Returns:
            Dictionary with preview data including images and download links.
        """
        if titles is None:
            titles = [f"Thumbnail {i+1}" for i in range(len(thumbnails))]

        preview_data = {
            "thumbnails": [],
            "download_links": []
        }

        for i, thumb in enumerate(thumbnails):
            # Convert to base64 for embedding
            thumb_data = thumb.getvalue()
            b64 = base64.b64encode(thumb_data).decode('utf-8')

            preview_data["thumbnails"].append({
                "index": i,
                "title": titles[i] if i < len(titles) else f"Thumbnail {i+1}",
                "image_data": b64,
                "mime_type": "image/png"
            })

            # Create download link
            download_name = f"thumbnail_{i+1}.png"
            preview_data["download_links"].append({
                "name": download_name,
                "content": base64.b64encode(thumb_data).decode('utf-8'),
                "mime_type": "image/png"
            })

        return preview_data

    def show_workbook_summary(
        self,
        blueprint: Dict[str, Any],
        theme: str = "sage_green"
    ) -> Dict[str, Any]:
        """Show a summary of the workbook blueprint."""
        summary = {
            "product_name": blueprint.get("metadata", {}).get("product_name", "Unknown"),
            "category": blueprint.get("category", "Unknown"),
            "theme": blueprint.get("theme", theme),
            "worksheet_count": len(blueprint.get("worksheets", [])),
            "total_columns": 0,
            "total_formulas": 0,
            "has_dashboard": any(
                ws.get("dashboard", False) for ws in blueprint.get("worksheets", [])
            ),
            "kpi_count": sum(
                len(ws.get("kpis", [])) for ws in blueprint.get("worksheets", [])
            )
        }

        # Count total columns
        for ws in blueprint.get("worksheets", []):
            summary["total_columns"] += len(ws.get("columns", []))

        return summary


def create_preview_from_blueprint(
    blueprint: Dict[str, Any],
    theme: str = "sage_green"
) -> Dict[str, Any]:
    """Create preview data from blueprint."""
    engine = PreviewEngine(theme=theme)
    return engine.show_workbook_summary(blueprint, theme)


# Export symbols
__all__ = [
    'PreviewEngine',
    'create_preview_from_blueprint',
]