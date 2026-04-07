import pdfplumber
import os
from pydantic import BaseModel
from .llm_provider import get_llm_provider

class GuardrailSchema(BaseModel):
    name: str
    intent: str
    originating_policy_document: str
    definition: str
    business_rules: str
    category: str
    enforcement_level: str
    scope: str

def extract_guardrails_from_pdf(file_path: str):
    text_content = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_content += text + "\n"
    except Exception as e:
        print(f"Failed to read PDF {file_path}: {e}")
        return []

    if not text_content.strip():
        return []

    try:
        provider = get_llm_provider()
        parsed_objects = provider.extract_guardrails(text_content, GuardrailSchema)
        return [g.model_dump() for g in parsed_objects]
    except Exception as e:
        print(f"LLM Extraction failed: {e}")
        return [{
            "name": "Extraction Failed",
            "intent": "Error in Python Backend",
            "originating_policy_document": "System",
            "definition": str(e),
            "business_rules": text_content[:200],
            "category": "Error",
            "enforcement_level": "Warn",
            "scope": "System"
        }]
