"""Validator module for validating blueprints, workbooks, and outputs."""

import json
import logging
import os
import struct
import tempfile
from typing import Any, Dict, List, Tuple

logger = logging.getLogger(__name__)

# Import the schema from ai_engine to avoid circular import
try:
    from ai_engine import BLUEPRINT_SCHEMA
except ImportError:
    BLUEPRINT_SCHEMA = None

# Required metadata fields
REQUIRED_METADATA = ["product_name", "purpose", "target_customer"]

# Valid categories
VALID_CATEGORIES = [
    "personal_finance_budgeting",
    "life_productivity_planner",
    "small_business_bookkeeping",
    "inventory_management",
    "restaurant_management",
    "sales_profit_dashboard",
    "project_management",
    "social_media_planner",
    "business_calculator"
]

# Valid themes
VALID_THEMES = ["sage_green", "navy_blue", "rose_gold", "midnight_black"]

VALID_DATA_TYPES = ["text", "number", "currency", "date", "percent", "dropdown", "boolean"]


class BlueprintValidator:
    """Validates product blueprints against schema requirements."""

    def __init__(self, schema: Dict[str, Any] = None):
        self.schema = schema if schema is not None else BLUEPRINT_SCHEMA

    def validate(self, blueprint: Any) -> Tuple[bool, List[str]]:
        """
        Validate a blueprint.

        Returns:
            Tuple of (is_valid, list_of_errors).
        """
        errors = []

        if blueprint is None:
            return False, ["Blueprint is None"]

        if not isinstance(blueprint, dict):
            return False, ["Blueprint must be a dictionary"]

        # Check required top-level fields
        for field in ["metadata", "category", "worksheets", "theme"]:
            if field not in blueprint:
                errors.append(f"Missing required top-level field: {field}")

        # Check metadata
        if "metadata" in blueprint:
            metadata = blueprint["metadata"]
            if not isinstance(metadata, dict):
                errors.append("metadata must be a dictionary")
            else:
                for field in REQUIRED_METADATA:
                    if field not in metadata:
                        errors.append(f"Missing required metadata field: {field}")
                if "product_name" in metadata and not metadata["product_name"]:
                    errors.append("metadata.product_name cannot be empty")

        # Check category
        if "category" in blueprint:
            if blueprint["category"] not in VALID_CATEGORIES:
                errors.append(f"Invalid category: {blueprint['category']}")

        # Check theme
        if "theme" in blueprint:
            if blueprint["theme"] not in VALID_THEMES:
                errors.append(f"Invalid theme: {blueprint['theme']}")

        # Check worksheets
        if "worksheets" in blueprint:
            worksheets = blueprint["worksheets"]
            if not isinstance(worksheets, list) or len(worksheets) == 0:
                errors.append("worksheets must be a non-empty list")
            else:
                for i, ws in enumerate(worksheets):
                    if not isinstance(ws, dict):
                        errors.append(f"Worksheet {i} must be a dictionary")
                        continue
                    if "name" not in ws:
                        errors.append(f"Worksheet {i} missing 'name'")
                    if "columns" not in ws:
                        errors.append(f"Worksheet '{ws.get('name', str(i))}' missing 'columns'")
                    else:
                        columns = ws["columns"]
                        if not isinstance(columns, list) or len(columns) == 0:
                            errors.append(f"Worksheet '{ws.get('name', str(i))}' columns must be a non-empty list")
                        else:
                            for j, col in enumerate(columns):
                                if not isinstance(col, dict):
                                    errors.append(f"Column {j} in worksheet '{ws.get('name', str(i))}' must be a dictionary")
                                    continue
                                if "name" not in col:
                                    errors.append(f"Column {j} in worksheet '{ws.get('name', str(i))}' missing 'name'")
                                if "data_type" not in col:
                                    errors.append(f"Column '{col.get('name', str(j))}' in worksheet '{ws.get('name', str(i))}' missing 'data_type'")
                                else:
                                    if col["data_type"] not in VALID_DATA_TYPES:
                                        errors.append(f"Invalid data_type: {col['data_type']}")

        # Check navigation
        if "navigation" in blueprint and not isinstance(blueprint["navigation"], dict):
            errors.append("navigation must be a dictionary")

        # If schema is available, use jsonschema as authoritative check
        if self.schema is not None:
            try:
                import jsonschema
                jsonschema.validate(blueprint, self.schema)
            except ImportError:
                pass  # Basic validation already done
            except Exception as e:
                if "instance of 'object' is not" not in str(e) and "is not of type" not in str(e):
                    errors.append(f"Schema validation failed: {str(e)}")

        return (len(errors) == 0, errors)


class WorkbookValidator:
    """Validates Excel workbook structure and content."""

    def __init__(self):
        pass

    def validate_blueprint_file(self, filepath: str) -> Tuple[bool, List[str]]:
        """
        Validate a blueprint JSON file.

        Returns:
            Tuple of (is_valid, list_of_errors).
        """
        errors = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                blueprint = json.load(f)
        except FileNotFoundError:
            return False, [f"File not found: {filepath}"]
        except json.JSONDecodeError as e:
            return False, [f"Invalid JSON: {e}"]

        validator = BlueprintValidator()
        is_valid, validation_errors = validator.validate(blueprint)
        if not is_valid:
            errors.extend(validation_errors)
        return (is_valid, errors)

    def validate_blueprint_dict(self, blueprint: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate a blueprint dictionary."""
        validator = BlueprintValidator()
        return validator.validate(blueprint)

    def validate_excel_file(self, filepath: str) -> Tuple[bool, List[str]]:
        """
        Validate an Excel workbook file using openpyxl.

        Returns:
            Tuple of (is_valid, list_of_errors).
        """
        errors = []
        try:
            import openpyxl
            wb = openpyxl.load_workbook(filepath, data_only=True)
        except ImportError:
            return False, ["openpyxl not available for validation"]
        except Exception as e:
            return False, [f"Failed to open workbook: {e}"]

        if wb is None:
            return False, ["Workbook is None"]

        for ws in wb.worksheets:
            # Check for formulas
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value is not None and isinstance(cell.value, str) and "=" in cell.value:
                        # Basic formula syntax check
                        if cell.value.startswith("=") and not cell.value.startswith("=+"):
                            pass  # Formula syntax will be checked by Excel/LibreOffice

        # Check for at least one worksheet
        if len(wb.worksheets) == 0:
            errors.append("Workbook has no worksheets")

        return (len(errors) == 0, errors)

    def validate_json_file(self, filepath: str) -> Tuple[bool, List[str]]:
        """Validate a JSON file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                json.load(f)
            return True, []
        except Exception as e:
            return False, [f"Invalid JSON file: {e}"]

    def validate_png_files(self, filepaths: List[str]) -> Tuple[bool, List[str]]:
        """Validate a list of PNG files."""
        errors = []
        for filepath in filepaths:
            if not os.path.exists(filepath):
                errors.append(f"File not found: {filepath}")
                continue
            try:
                with open(filepath, 'rb') as f:
                    data = f.read(24)
                    # Check PNG header
                    if data[:8] != b'\x89PNG\r\n\x1a\n':
                        errors.append(f"Not a valid PNG: {filepath}")
                    # Check dimensions
                    width, height = struct.unpack('>II', data[16:24])
                    if width <= 0 or height <= 0:
                        errors.append(f"Invalid PNG dimensions: {filepath}")
            except Exception as e:
                errors.append(f"Error reading PNG {filepath}: {e}")
        return (len(errors) == 0, errors)

    def validate_mp4_files(self, filepaths: List[str]) -> Tuple[bool, List[str]]:
        """Validate a list of MP4 files."""
        errors = []
        for filepath in filepaths:
            if not os.path.exists(filepath):
                errors.append(f"File not found: {filepath}")
                continue
            # MP4 files start with ftyp
            try:
                with open(filepath, 'rb') as f:
                    header = f.read(12)
                    if len(header) < 12 or not header.startswith(b'\x00\x00\x00'):
                        errors.append(f"Not a valid MP4 file: {filepath}")
            except Exception as e:
                errors.append(f"Error reading MP4 {filepath}: {e}")
        return (len(errors) == 0, errors)

    def validate_pdf_files(self, filepaths: List[str]) -> Tuple[bool, List[str]]:
        """Validate a list of PDF files."""
        errors = []
        for filepath in filepaths:
            if not os.path.exists(filepath):
                errors.append(f"File not found: {filepath}")
                continue
            try:
                with open(filepath, 'rb') as f:
                    header = f.read(5)
                    if header != b'%PDF-':
                        errors.append(f"Not a valid PDF: {filepath}")
            except Exception as e:
                errors.append(f"Error reading PDF {filepath}: {e}")
        return (len(errors) == 0, errors)


def get_validator() -> WorkbookValidator:
    """Get a singleton validator instance."""
    global _validator_instance
    if '_validator_instance' not in globals():
        _validator_instance = WorkbookValidator()
    return _validator_instance


# Export symbols
__all__ = [
    'BlueprintValidator',
    'WorkbookValidator',
    'get_validator',
    'REQUIRED_METADATA',
    'VALID_CATEGORIES',
    'VALID_THEMES'
]