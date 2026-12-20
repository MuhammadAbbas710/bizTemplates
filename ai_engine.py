"""AI Engine module for generating product blueprints using Google Gemini API."""

import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# JSON Schema for validating blueprints
BLUEPRINT_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "ProductBlueprint",
    "type": "object",
    "required": ["metadata", "category", "worksheets", "theme"],
    "properties": {
        "metadata": {
            "type": "object",
            "required": ["product_name", "purpose", "target_customer"],
            "properties": {
                "product_name": {"type": "string", "minLength": 1},
                "purpose": {"type": "string"},
                "target_customer": {"type": "string"},
                "category": {"type": "string"},
                "theme": {"type": "string"},
                "instructions": {"type": "string"},
                "version": {"type": "string"}
            }
        },
        "category": {
            "type": "string",
            "enum": [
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
        },
        "theme": {
            "type": "string",
            "enum": ["sage_green", "navy_blue", "rose_gold", "midnight_black"]
        },
        "worksheets": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name", "description", "columns"],
                "properties": {
                    "name": {"type": "string", "minLength": 1},
                    "description": {"type": "string"},
                    "type": {"type": "string"},
                    "columns": {
                        "type": "array",
                        "minItems": 1,
                        "items": {
                            "type": "object",
                            "required": ["name", "data_type"],
                            "properties": {
                                "name": {"type": "string"},
                                "data_type": {
                                    "type": "string",
                                    "enum": ["text", "number", "currency", "date", "percent", "dropdown", "boolean"]
                                },
                                "formula": {"type": "string"},
                                "width": {"type": "integer", "minimum": 5, "maximum": 100},
                                "dropdown_options": {"type": "array", "items": {"type": "string"}},
                                "conditional_format": {"type": "object"},
                                "is_input_cell": {"type": "boolean"},
                                "default_value": {}
                            }
                        }
                    },
                    "formulas": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "cell": {"type": "string"},
                                "formula": {"type": "string"},
                                "description": {"type": "string"}
                            }
                        }
                    },
                    "charts": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "type": {"type": "string", "enum": ["bar", "line", "pie", "doughnut", "scatter"]},
                                "title": {"type": "string"},
                                "data_range": {"type": "string"},
                                "category_range": {"type": "string"},
                                "position": {"type": "string"}
                            }
                        }
                    },
                    "kpis": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "label": {"type": "string"},
                                "cell_reference": {"type": "string"},
                                "format": {"type": "string", "enum": ["currency", "number", "percent"]},
                                "icon": {"type": "string"}
                            }
                        }
                    },
                    "validation": {
                        "type": "object",
                        "properties": {
                            "range": {"type": "string"},
                            "rule_type": {"type": "string"},
                            "error_message": {"type": "string"}
                        }
                    },
                    "sample_data": {"type": "array", "items": {"type": "array"}},
                    "freeze_panes": {"type": "string"},
                    "dashboard": {"type": "boolean"}
                }
            }
        },
        "navigation": {
            "type": "object",
            "properties": {
                "main_menu_sheet": {"type": "string"},
                "sheets": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "link_to": {"type": "string"},
                            "icon": {"type": "string"}
                        }
                    }
                }
            }
        },
        "sample_data_overview": {"type": "string"},
        "instructions": {"type": "string"}
    }
}


class AIEngine:
    """Handles Gemini AI interactions and blueprint generation."""

    def __init__(self, api_key: str, model_name: str = "gemini-2.0-flash-exp"):
        self.api_key = api_key
        self.model_name = model_name
        self.client = None
        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the Gemini client."""
        try:
            from google import genai
            self.client = genai.Client(api_key=self.api_key)
            logger.info(f"Gemini client initialized with model {self.model_name}")
        except ImportError:
            logger.error("google-genai package not installed")
            self.client = None
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            self.client = None

    def is_available(self) -> bool:
        """Check if the AI engine is available."""
        return self.client is not None

    def generate_blueprint(
        self,
        product_prompt: str,
        reference_image_description: Optional[str] = None,
        voice_command: Optional[str] = None,
        category: Optional[str] = None,
        theme: str = "sage_green"
    ) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """
        Generate a product blueprint using Gemini AI.

        Returns:
            Tuple of (blueprint_dict, error_message). One will be None.
        """
        if not self.is_available():
            return None, "Gemini AI client not available. Please check your API key."

        # Build the prompt
        prompt = self._build_blueprint_prompt(
            product_prompt,
            reference_image_description,
            voice_command,
            category,
            theme
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            if not response or not response.text:
                return None, "Empty response from Gemini API."

            # Try to parse JSON from response
            blueprint = self._extract_json(response.text)

            if blueprint is None:
                return None, "Failed to parse JSON blueprint from AI response."

            # Validate the blueprint
            is_valid, validation_error = self.validate_blueprint(blueprint)
            if not is_valid:
                return None, f"Blueprint validation failed: {validation_error}"

            logger.info(f"Blueprint generated successfully: {blueprint.get('metadata', {}).get('product_name', 'Unknown')}")
            return blueprint, None

        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return None, f"Gemini API error: {str(e)}"

    def _build_blueprint_prompt(
        self,
        product_prompt: str,
        reference_image_description: Optional[str],
        voice_command: Optional[str],
        category: Optional[str],
        theme: str
    ) -> str:
        """Build the prompt for generating a product blueprint."""

        # Combine all inputs into a single product requirement
        combined_requirements = product_prompt
        if voice_command:
            combined_requirements += f"\n\nVoice command instructions: {voice_command}"
        if reference_image_description:
            combined_requirements += f"\n\nReference image analysis: {reference_image_description}"

        prompt = f"""You are an expert product architect specializing in Excel-based digital products for Etsy.

PRODUCT REQUIREMENTS:
{combined_requirements}

REQUESTED CATEGORY: {category or "Auto-detect from prompt"}
REQUESTED THEME: {theme}

TASK:
Create a complete, structured JSON product blueprint for a premium automated Excel workbook.
The blueprint must be valid JSON matching this exact schema:

{json.dumps(BLUEPRINT_SCHEMA, indent=2)}

REQUIREMENTS:
1. Output ONLY valid JSON - no markdown code blocks, no explanatory text
2. Create 3-8 worksheets based on the product requirements
3. Each worksheet needs: name, description, type, columns (with data_type, formula, width, dropdown_options, conditional_format, is_input_cell, default_value)
4. Include formulas for calculations where needed
5. Include charts and KPIs for dashboard worksheets
6. Include data validation rules
7. Include sample data where appropriate
8. Set freeze panes for readability
9. Define navigation between worksheets
10. Choose appropriate theme colors
11. Write clear instructions for the end user

The product must be professional, production-ready, and ready for sale on Etsy as a digital product.

Return only the JSON object."""

        return prompt

    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract JSON object from text response."""
        text = text.strip()

        # Remove markdown code blocks if present
        if text.startswith("```"):
            # Find the JSON content between code blocks
            lines = text.split("\n")
            # Skip the opening ```json or ```
            start_idx = 1
            for i, line in enumerate(lines):
                if line.strip().startswith("```"):
                    start_idx = i + 1
                    break

            end_idx = len(lines)
            for i in range(len(lines) - 1, -1, -1):
                if lines[i].strip().endswith("```"):
                    end_idx = i
                    break

            text = "\n".join(lines[start_idx:end_idx]).strip()

        # Try to find JSON object in text
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to find JSON between first { and last }
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            json_str = text[start:end]
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError):
            pass

        return None

    def validate_blueprint(self, blueprint: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Validate blueprint against schema."""
        try:
            import jsonschema
            jsonschema.validate(blueprint, BLUEPRINT_SCHEMA)
            return True, None
        except ImportError:
            # Fallback: basic structural validation
            return self._basic_validate(blueprint)
        except jsonschema.ValidationError as e:
            return False, str(e.message)

    def _basic_validate(self, blueprint: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Basic structural validation when jsonschema is not available."""
        if not isinstance(blueprint, dict):
            return False, "Blueprint must be a dictionary"

        if "metadata" not in blueprint:
            return False, "Missing required field: metadata"

        metadata = blueprint.get("metadata", {})
        for field in ["product_name", "purpose", "target_customer"]:
            if field not in metadata:
                return False, f"Missing required metadata field: {field}"

        if "worksheets" not in blueprint:
            return False, "Missing required field: worksheets"

        if not blueprint["worksheets"] or not isinstance(blueprint["worksheets"], list):
            return False, "worksheets must be a non-empty list"

        for i, ws in enumerate(blueprint["worksheets"]):
            if "name" not in ws:
                return False, f"Worksheet {i} missing required field: name"
            if "columns" not in ws:
                return False, f"Worksheet '{ws.get('name', 'unknown')}' missing required field: columns"
            if not ws["columns"] or not isinstance(ws["columns"], list):
                return False, f"Worksheet '{ws.get('name', 'unknown')}' columns must be a non-empty list"
            for j, col in enumerate(ws["columns"]):
                if "name" not in col:
                    return False, f"Worksheet '{ws['name']}', column {j} missing field: name"
                if "data_type" not in col:
                    return False, f"Worksheet '{ws['name']}', column {j} missing field: data_type"

        return True, None

    def enhance_blueprint_with_voice(
        self,
        current_blueprint: Dict[str, Any],
        voice_command: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """Use voice command to enhance/modify an existing blueprint."""
        if not self.is_available():
            return None, "Gemini AI client not available."

        prompt = f"""You are an expert product architect. Modify the following Excel product blueprint based on the user's voice command.

CURRENT BLUEPRINT:
{json.dumps(current_blueprint, indent=2)}

VOICE COMMAND: {voice_command}

TASK:
Update the blueprint to reflect the voice command instructions. Output ONLY the complete updated JSON blueprint.
Make minimal changes - only modify what the voice command requests.
Return valid JSON only, no markdown or explanation."""

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            if not response or not response.text:
                return None, "Empty response from Gemini API."

            blueprint = self._extract_json(response.text)
            if blueprint is None:
                return None, "Failed to parse updated blueprint from AI response."

            is_valid, validation_error = self.validate_blueprint(blueprint)
            if not is_valid:
                return None, f"Updated blueprint validation failed: {validation_error}"

            logger.info("Blueprint updated via voice command")
            return blueprint, None

        except Exception as e:
            logger.error(f"Gemini API error during voice enhancement: {e}")
            return None, f"Gemini API error: {str(e)}"

    def generate_voice_transcription(self, audio_bytes: bytes) -> Tuple[Optional[str], Optional[str]]:
        """Transcribe audio using Gemini."""
        if not self.is_available():
            return None, "Gemini AI client not available."

        try:
            import base64
            audio_b64 = base64.b64encode(audio_bytes).decode('utf-8')

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=[
                    {"text": "Transcribe this audio file into text. Return only the transcribed text."},
                    {"inline_data": {"mime_type": "audio/wav", "data": audio_b64}}
                ]
            )

            if not response or not response.text:
                return None, "Empty response from Gemini API."

            return response.text.strip(), None

        except Exception as e:
            logger.error(f"Audio transcription error: {e}")
            return None, f"Audio transcription error: {str(e)}"


# Singleton instance pattern
_ai_engine_instance = None


def get_ai_engine(api_key: str = None) -> AIEngine:
    """Get or create AI engine instance."""
    global _ai_engine_instance
    if _ai_engine_instance is None or api_key:
        _ai_engine_instance = AIEngine(api_key=api_key) if api_key else AIEngine(api_key="")
    return _ai_engine_instance