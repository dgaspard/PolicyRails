"""
Validation utilities for guardrail import/export operations.
"""
from typing import Dict, List, Any, Tuple
from pydantic import ValidationError


class GuardrailImportError:
    """Represents a validation error for a guardrail item during import."""
    def __init__(self, index: int, item: Dict[str, Any], errors: List[str]):
        self.index = index
        self.item = item
        self.errors = errors

    def to_dict(self):
        return {
            "index": self.index,
            "item": self.item,
            "errors": self.errors
        }


class GuardrailConflict:
    """Represents a duplicate guardrail conflict during import."""
    def __init__(self, index: int, item: Dict[str, Any], existing_id: int, existing_name: str):
        self.index = index
        self.item = item
        self.existing_id = existing_id
        self.existing_name = existing_name

    def to_dict(self):
        return {
            "index": self.index,
            "item": self.item,
            "existing_id": self.existing_id,
            "existing_name": self.existing_name
        }


def validate_guardrail_item(item: Dict[str, Any], index: int, schema_class: type) -> Tuple[bool, List[str]]:
    """
    Validate a single guardrail item against the schema.
    
    Returns:
        Tuple of (is_valid, errors_list)
    """
    errors = []
    
    # Check required fields
    required_fields = ["name", "intent", "definition", "business_rules", "category", "enforcement_level", "scope"]
    missing_fields = [f for f in required_fields if f not in item or item[f] is None or str(item[f]).strip() == ""]
    if missing_fields:
        errors.append(f"Missing required fields: {', '.join(missing_fields)}")
    
    # Try to validate with pydantic schema
    try:
        schema_class(**item)
    except ValidationError as e:
        for error in e.errors():
            field = error.get("loc", ["unknown"])[0]
            msg = error.get("msg", "Invalid value")
            errors.append(f"Field '{field}': {msg}")
    
    # Validate enforcement level
    valid_levels = ["Block", "Warn", "Audit"]
    if "enforcement_level" in item and item["enforcement_level"] not in valid_levels:
        errors.append(f"enforcement_level must be one of {valid_levels}")
    
    return len(errors) == 0, errors


def detect_duplicate_guardrails(
    items: List[Dict[str, Any]], 
    existing_guardrails: List[Any]
) -> List[GuardrailConflict]:
    """
    Detect duplicate guardrails by name.
    
    Args:
        items: List of guardrail items to import
        existing_guardrails: List of existing guardrail objects from database
    
    Returns:
        List of GuardrailConflict objects for duplicates found
    """
    conflicts = []
    existing_names = {g.name: g.id for g in existing_guardrails}
    
    for index, item in enumerate(items):
        if "name" in item and item["name"] in existing_names:
            conflicts.append(
                GuardrailConflict(
                    index=index,
                    item=item,
                    existing_id=existing_names[item["name"]],
                    existing_name=item["name"]
                )
            )
    
    return conflicts


def sanitize_guardrail_data(item: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitize guardrail data for safe import.
    
    - Trim whitespace from string fields
    - Ensure all required fields are present
    - Remove extra fields not in schema
    """
    allowed_fields = {
        "name", "intent", "definition", "business_rules", 
        "category", "enforcement_level", "scope", "originating_policy_document"
    }
    
    sanitized = {}
    for field in allowed_fields:
        if field in item:
            value = item[field]
            if isinstance(value, str):
                value = value.strip()
            sanitized[field] = value
    
    # Add defaults if missing
    if "category" not in sanitized or not sanitized["category"]:
        sanitized["category"] = "General"
    if "enforcement_level" not in sanitized or not sanitized["enforcement_level"]:
        sanitized["enforcement_level"] = "Audit"
    if "scope" not in sanitized or not sanitized["scope"]:
        sanitized["scope"] = "Global"
    if "originating_policy_document" not in sanitized or not sanitized["originating_policy_document"]:
        sanitized["originating_policy_document"] = "Unknown"
    
    return sanitized
