"""Excel Engine module for creating professional Excel workbooks."""

import io
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import BarChart, LineChart, PieChart, DoughnutChart, Reference
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.comments import Comment

from utils import (
    get_theme_color,
    hex_to_rgb,
    rgb_to_hex,
    THEMES,
    DEFAULT_THEME
)

logger = logging.getLogger(__name__)


def hex_to_argb(hex_color: str) -> str:
    """Convert hex color to aRGB format for openpyxl."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 6:
        return "FF" + hex_color
    elif len(hex_color) == 8:
        return hex_color
    else:
        hex_color = hex_color[:6].ljust(6, "0")
        return "FF" + hex_color


class ExcelEngine:
    """Creates professional Excel workbooks from validated blueprints."""

    def __init__(self, theme: str = "sage_green"):
        self.theme = theme
        self.theme_colors = THEMES.get(theme, THEMES[DEFAULT_THEME])

    def create_workbook(self, blueprint: Dict[str, Any]) -> io.BytesIO:
        """
        Create a complete Excel workbook from a blueprint.

        Args:
            blueprint: Validated blueprint dictionary.

        Returns:
            BytesIO object containing the Excel workbook.
        """
        try:
            workbook = Workbook()

            # Remove default sheet
            default_sheet = workbook.active
            workbook.remove(default_sheet)

            metadata = blueprint.get("metadata", {})
            worksheets = blueprint.get("worksheets", [])
            category = blueprint.get("category", "personal_finance_budgeting")
            navigation = blueprint.get("navigation", {})

            # Create each worksheet
            for ws_data in worksheets:
                self._create_worksheet(workbook, ws_data, category, navigation)

            # Create navigation/main menu sheet if specified
            main_menu = navigation.get("main_menu_sheet")
            if main_menu:
                self._create_navigation_sheet(workbook, navigation, category)

            # Move main menu to first position if it exists
            if main_menu and main_menu in workbook.sheetnames:
                workbook.move_sheet(main_menu, offset=-len(workbook.sheetnames) + 1)

            # Save to BytesIO
            buffer = io.BytesIO()
            workbook.save(buffer)
            buffer.seek(0)

            logger.info(f"Workbook created: {len(workbook.sheetnames)} sheets")
            return buffer

        except Exception as e:
            logger.error(f"Error creating workbook: {e}")
            raise

    def _create_worksheet(
        self,
        workbook: Workbook,
        ws_data: Dict[str, Any],
        category: str,
        navigation: Dict[str, Any]
    ) -> None:
        """Create a single worksheet from blueprint data."""
        sheet_name = ws_data.get("name", "Sheet1")
        ws = workbook.create_sheet(title=sheet_name[:31])

        columns = ws_data.get("columns", [])
        descriptions = ws_data.get("description", "")
        is_dashboard = ws_data.get("dashboard", False)
        freeze_panes = ws_data.get("freeze_panes", "A1")
        charts = ws_data.get("charts", [])
        kpis = ws_data.get("kpis", [])
        validation = ws_data.get("validation", {})
        sample_data = ws_data.get("sample_data", [])
        formulas = ws_data.get("formulas", [])

        # Apply title and header
        if is_dashboard:
            self._create_dashboard_sheet(ws, ws_data, category)
        else:
            self._create_standard_sheet(
                ws, columns, descriptions, freeze_panes,
                validation, sample_data, formulas, category
            )

        # Add charts
        self._add_charts(ws, charts)

        # Add conditional formatting if specified
        self._apply_conditional_formatting(ws, columns, ws_data)

    def _create_standard_sheet(
        self,
        ws,
        columns: List[Dict[str, Any]],
        description: str,
        freeze_panes: str,
        validation: Dict[str, Any],
        sample_data: List[List[Any]],
        formulas: List[Dict[str, str]],
        category: str
    ) -> None:
        """Create a standard worksheet with headers, formatting, and data."""
        # Set up styles
        header_fill = PatternFill(
            start_color=hex_to_argb(self.theme_colors["table_header"]),
            end_color=hex_to_argb(self.theme_colors["table_header"]),
            fill_type="solid"
        )
        header_font = Font(
            color=hex_to_argb("FFFFFF"),
            bold=True,
            size=11,
            name="Calibri"
        )
        header_alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )
        thin_border = Border(
            left=Side(style="thin", color="CCCCCC"),
            right=Side(style="thin", color="CCCCCC"),
            top=Side(style="thin", color="CCCCCC"),
            bottom=Side(style="thin", color="CCCCCC")
        )
        cell_font = Font(
            color=hex_to_argb(self.theme_colors["text"]),
            size=10,
            name="Calibri"
        )

        # Write description in row 1
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(5, len(columns)))
        desc_cell = ws.cell(row=1, column=1, value=description)
        desc_cell.font = Font(
            color=hex_to_argb(self.theme_colors["primary"]),
            bold=True,
            size=12,
            name="Calibri"
        )
        desc_cell.alignment = Alignment(horizontal="left", vertical="center")

        # Write headers in row 3
        header_row = 3
        for col_idx, col_data in enumerate(columns, start=1):
            cell = ws.cell(row=header_row, column=col_idx, value=col_data.get("name", ""))
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = thin_border

        # Write sample data
        current_row = header_row + 1
        if sample_data:
            for row_data in sample_data:
                for col_idx, value in enumerate(row_data, start=1):
                    cell = ws.cell(row=current_row, column=col_idx, value=value)
                    cell.font = cell_font
                    cell.border = thin_border
                    cell.alignment = Alignment(
                        horizontal="left",
                        vertical="center",
                        wrap_text=True
                    )
                current_row += 1

        # Write formulas
        for formula_data in formulas:
            cell_ref = formula_data.get("cell", "")
            formula_value = formula_data.get("formula", "")
            desc = formula_data.get("description", "")
            if cell_ref and formula_value:
                try:
                    ws[cell_ref] = formula_value
                    formula_cell = ws[cell_ref]
                    formula_cell.font = Font(
                        color=hex_to_argb(self.theme_colors.get("success", "4A90E2")),
                        bold=True,
                        size=11,
                        name="Calibri"
                    )
                    formula_cell.fill = PatternFill(
                        start_color="E6F3FF",
                        end_color="E6F3FF",
                        fill_type="solid"
                    )
                    formula_cell.border = thin_border
                except Exception as e:
                    logger.warning(f"Could not set formula {cell_ref}: {e}")

        # Set column widths
        for col_idx, col_data in enumerate(columns, start=1):
            col_name = col_data.get("name", "")
            width = col_data.get("width")
            if width:
                ws.column_dimensions[get_column_letter(col_idx)].width = width
            else:
                # Auto width based on header name
                ws.column_dimensions[get_column_letter(col_idx)].width = max(len(col_name) + 2, 12)

        # Set freeze panes
        if freeze_panes and freeze_panes != "A1":
            ws.freeze_panes = freeze_panes
        else:
            ws.freeze_panes = "A4"

        # Add data validation
        self._add_data_validation(ws, columns)

        # Add borders to all data cells
        for row in ws.iter_rows(min_row=header_row + 1, max_row=current_row - 1):
            for cell in row:
                if cell.value is not None:
                    cell.border = thin_border

        # Add row heights for header
        ws.row_dimensions[header_row].height = 30

    def _create_dashboard_sheet(
        self,
        ws,
        ws_data: Dict[str, Any],
        category: str
    ) -> None:
        """Create a dashboard worksheet with KPI cards and charts."""
        # Dashboard title
        ws.merge_cells("A1:D1")
        title_cell = ws["A1"]
        title_cell.value = ws_data.get("name", "Dashboard")
        title_cell.font = Font(
            color=hex_to_argb(self.theme_colors["primary"]),
            bold=True,
            size=16,
            name="Calibri"
        )
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 30

        # KPI cards section
        kpis = ws_data.get("kpis", [])
        if kpis:
            ws.merge_cells("A3:D3")
            kpi_title = ws["A3"]
            kpi_title.value = "Key Performance Indicators"
            kpi_title.font = Font(
                color=self.theme_colors["primary"],
                bold=True,
                size=12,
                name="Calibri"
            )

            for i, kpi in enumerate(kpis):
                col = i % 4 + 1
                row = 4 + i // 4

                # KPI card
                card_fill = PatternFill(
                    start_color=self.theme_colors["card_bg"].lstrip("#"),
                    end_color=self.theme_colors["card_bg"].lstrip("#"),
                    fill_type="solid"
                )

                label_cell = ws.cell(row=row, column=col, value=kpi.get("label", "KPI"))
                label_cell.fill = card_fill
                label_cell.font = Font(color=hex_to_argb(self.theme_colors["text"]), size=10, bold=True, name="Calibri")
                label_cell.border = Border(
                    left=Side(style="thin", color="CCCCCC"),
                    right=Side(style="thin", color="CCCCCC"),
                    top=Side(style="thin", color="CCCCCC"),
                    bottom=Side(style="thin", color="CCCCCC")
                )

                value_cell_ref = kpi.get("cell_reference", "")
                if value_cell_ref:
                    try:
                        ws[value_cell_ref] = kpi.get("default_value", 0)
                        val_cell = ws[value_cell_ref]
                        val_cell.fill = card_fill
                        val_cell.font = Font(
                            color=hex_to_argb(self.theme_colors.get("accent", "8FA998")),
                            size=18,
                            bold=True,
                            name="Calibri"
                        )
                        val_cell.border = Border(
                            left=Side(style="thin", color="CCCCCC"),
                            right=Side(style="thin", color="CCCCCC"),
                            top=Side(style="thin", color="CCCCCC"),
                            bottom=Side(style="thin", color="CCCCCC")
                        )
                    except Exception:
                        pass

    def _create_navigation_sheet(
        self,
        workbook: Workbook,
        navigation: Dict[str, Any],
        category: str
    ) -> None:
        """Create a navigation/main menu worksheet."""
        sheet_name = navigation.get("main_menu_sheet", "Main Menu")
        ws = workbook.create_sheet(title=sheet_name[:31])

        # Title
        ws.merge_cells("A1:C1")
        title_cell = ws["A1"]
        title_cell.value = f"{navigation.get('title', 'Product Navigation')}"
        title_cell.font = Font(
            color=self.theme_colors["primary"],
            bold=True,
            size=18,
            name="Calibri"
        )
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 40

        # Subtitle
        ws.merge_cells("A2:C2")
        subtitle_cell = ws["A2"]
        subtitle_cell.value = "Click a worksheet below to navigate"
        subtitle_cell.font = Font(
            color=self.theme_colors["secondary_text"],
            italic=True,
            size=11,
            name="Calibri"
        )
        subtitle_cell.alignment = Alignment(horizontal="center", vertical="center")

        # Navigation buttons
        sheets = navigation.get("sheets", [])
        row = 4
        for sheet in sheets:
            name = sheet.get("name", "")
            link_to = sheet.get("link_to", "")

            # Create hyperlink-style button
            btn_cell = ws.cell(row=row, column=1, value=f"▶ {name}")
            btn_cell.fill = PatternFill(
                start_color=hex_to_argb(self.theme_colors["primary"]),
                end_color=hex_to_argb(self.theme_colors["primary"]),
                fill_type="solid"
            )
            btn_cell.font = Font(color=hex_to_argb("FFFFFF"), bold=True, size=12, name="Calibri")
            btn_cell.alignment = Alignment(horizontal="center", vertical="center")
            btn_cell.border = Border(
                left=Side(style="thin", color="CCCCCC"),
                right=Side(style="thin", color="CCCCCC"),
                top=Side(style="thin", color="CCCCCC"),
                bottom=Side(style="thin", color="CCCCCC")
            )
            ws.row_dimensions[row].height = 40
            row += 1

    def _add_data_validation(self, ws, columns: List[Dict[str, Any]]) -> None:
        """Add data validation rules to worksheet columns."""
        header_row = 3
        for col_idx, col_data in enumerate(columns, start=1):
            col_name = col_data.get("name", "")
            data_type = col_data.get("data_type", "")
            dropdown_options = col_data.get("dropdown_options", [])

            if dropdown_options and data_type == "dropdown":
                # Create dropdown list
                formula1 = '"' + ",".join(dropdown_options) + '"'
                dv = DataValidation(
                    type="list",
                    formula1=formula1,
                    allow_blank=True,
                    showErrorMessage=True,
                    errorTitle="Invalid Entry",
                    error=f"Please select from: {', '.join(dropdown_options[:5])}"
                )
                ws.add_data_validation(dv)
                col_letter = get_column_letter(col_idx)
                dv.add(f"{col_letter}4:{col_letter}1000")

            elif data_type == "number":
                dv = DataValidation(
                    type="decimal",
                    operator="between",
                    formula1=0,
                    formula2=1000000,
                    allow_blank=True,
                    showErrorMessage=True,
                    errorTitle="Invalid Number",
                    error="Please enter a valid number between 0 and 1,000,000"
                )
                ws.add_data_validation(dv)
                col_letter = get_column_letter(col_idx)
                dv.add(f"{col_letter}4:{col_letter}1000")

            elif data_type == "date":
                dv = DataValidation(
                    type="date",
                    operator="between",
                    formula1="DATE(2020,1,1)",
                    formula2="DATE(2030,12,31)",
                    allow_blank=True,
                    showErrorMessage=True,
                    errorTitle="Invalid Date",
                    error="Please enter a valid date between 2020 and 2030"
                )
                ws.add_data_validation(dv)
                col_letter = get_column_letter(col_idx)
                dv.add(f"{col_letter}4:{col_letter}1000")

    def _add_charts(self, ws, charts: List[Dict[str, Any]]) -> None:
        """Add charts to worksheet."""
        for chart_data in charts:
            chart_type = chart_data.get("type", "bar")
            title = chart_data.get("title", "Chart")
            data_range = chart_data.get("data_range", "")
            category_range = chart_data.get("category_range", "")
            position = chart_data.get("position", "F5")

            try:
                if chart_type == "bar":
                    chart = BarChart()
                elif chart_type == "line":
                    chart = LineChart()
                elif chart_type == "pie":
                    chart = PieChart()
                elif chart_type == "doughnut":
                    chart = DoughnutChart()
                else:
                    chart = BarChart()

                chart.title = title

                if data_range:
                    data = Reference(ws, range_string=data_range)
                    chart.add_data(data, titles_from_data=True)

                if category_range:
                    cats = Reference(ws, range_string=category_range)
                    chart.set_categories(cats)

                chart.width = 12
                chart.height = 8
                ws.add_chart(chart, position)

            except Exception as e:
                logger.warning(f"Could not add chart {title}: {e}")

    def _apply_conditional_formatting(
        self,
        ws,
        columns: List[Dict[str, Any]],
        ws_data: Dict[str, Any]
    ) -> None:
        """Apply conditional formatting to cells."""
        conditional_format = ws_data.get("conditional_format", {})
        if not conditional_format:
            return

        # Apply conditional formatting to numeric columns
        for col_idx, col_data in enumerate(columns, start=1):
            col_name = col_data.get("name", "")
            data_type = col_data.get("data_type", "")

            if data_type in ["number", "currency", "percent"]:
                col_letter = get_column_letter(col_idx)
                range_str = f"{col_letter}4:{col_letter}100"

                # Highlight high values in green, low in red
                ws.conditional_formatting.add(
                    range_str,
                    CellIsRule(
                        operator="greaterThan",
                        formula=[str(conditional_format.get("high_threshold", 1000))],
                        fill=PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),
                        font=Font(color="006100", bold=True)
                    )
                )
                ws.conditional_formatting.add(
                    range_str,
                    CellIsRule(
                        operator="lessThan",
                        formula=[str(conditional_format.get("low_threshold", 100))],
                        fill=PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"),
                        font=Font(color="9C0006", bold=True)
                    )
                )

    def add_navigation_links(self, workbook: Workbook, navigation: Dict[str, Any]) -> None:
        """Add navigation hyperlinks between worksheets."""
        sheets = navigation.get("sheets", [])
        for sheet in sheets:
            name = sheet.get("name", "")
            link_to = sheet.get("link_to", "")
            if name in workbook.sheetnames and link_to in workbook.sheetnames:
                ws = workbook[name]
                cell = ws["A1"]
                cell.hyperlink = f"#'{link_to}'!A1"
                cell.font = Font(
                    color=self.theme_colors.get("accent", "8FA998"),
                    underline="single",
                    size=11,
                    name="Calibri"
                )

    def recalculate_workbook(self, filepath: str) -> bool:
        """
        Recalculate workbook formulas using LibreOffice headless.
        Returns True if recalculation succeeded, False otherwise.
        """
        try:
            import subprocess
            import os

            result = subprocess.run(
                [
                    "libreoffice",
                    "--headless",
                    "--convert-to",
                    "xlsx",
                    "--outdir",
                    os.path.dirname(filepath),
                    filepath
                ],
                capture_output=True,
                text=True,
                timeout=60
            )
            return result.returncode == 0
        except FileNotFoundError:
            logger.warning("LibreOffice not available for formula recalculation")
            return False
        except Exception as e:
            logger.error(f"Recalculation error: {e}")
            return False


def create_workbook_from_blueprint(
    blueprint: Dict[str, Any],
    theme: str = "sage_green"
) -> io.BytesIO:
    """Convenience function to create workbook from blueprint."""
    engine = ExcelEngine(theme=theme)
    return engine.create_workbook(blueprint)

def create_workbook_with_minimal(
    blueprint: Dict[str, Any],
    theme: str = "sage_green"
) -> io.BytesIO:
    """Create workbook with minimal formatting to avoid color issues."""
    engine = ExcelEngine(theme=theme)
    workbook = Workbook()

    # Remove default sheet
    default_sheet = workbook.active
    workbook.remove(default_sheet)

    # Copy worksheets with minimal formatting
    for ws_data in blueprint.get("worksheets", []):
        ws = workbook.create_sheet(title=ws_data.get("name", "Sheet1")[:31])

        # Add basic structure without complex formatting
        columns = ws_data.get("columns", [])
        for col_idx, col_data in enumerate(columns, start=1):
            col_name = col_data.get("name", "")
            width = col_data.get("width")
            if width:
                ws.column_dimensions[get_column_letter(col_idx)].width = width

        # Add header row
        header_row = 1
        for col_idx, col_data in enumerate(columns, start=1):
            cell = ws.cell(row=header_row, column=col_idx, value=col_data.get("name", ""))
            cell.font = Font(bold=True, size=11, color="000000")

        # Add sample data
        sample_data = ws_data.get("sample_data", [])
        current_row = 2
        for row_data in sample_data:
            for col_idx, value in enumerate(row_data, start=1):
                cell = ws.cell(row=current_row, column=col_idx, value=value)
                cell.font = Font(size=10)
            current_row += 1

        # Add freeze panes
        ws.freeze_panes = "A4"

    buffer = io.BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return buffer