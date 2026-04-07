import os
from abc import ABC, abstractmethod
from pydantic import BaseModel
from google import genai
import openai

class BaseLLMProvider(ABC):
    @abstractmethod
    def extract_guardrails(self, text: str, schema_class: type[BaseModel]) -> list[BaseModel]:
        """Process text and return an array of Pydantic objects matching the schema."""
        pass


class GeminiProvider(BaseLLMProvider):
    def extract_guardrails(self, text: str, schema_class: type[BaseModel]) -> list[BaseModel]:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here":
            raise ValueError("GEMINI_API_KEY is not valid.")
            
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
You are an expert technical document and policy analyst. Your job is to parse this document and extract granular, actionable engineering guardrails.

CRITICAL INSTRUCTIONS:
1. ONLY extract DIGITAL security policies and guardrails (e.g., password length, TLS versions, encryption algorithms, API standards).
2. DISCARD ALL PHYSICAL security policies (e.g., keycards, cameras, doors, physical server room access).
3. If a policy contains multiple technical constraints, extract them as separate, fine-grained guardrails.
4. `name`: A clear, specific title for the guardrail.
5. `intent`: The absolute "why" behind the constraint (business or security value).
6. `definition`: The strict technical bounds (e.g., exact length, nullable flags, regex strings, cipher names).
7. `business_rules`: Describe the overarching business logic mapping to the definition.
8. `category`: Select ONE: "IAM", "Networking", "Cryptography", "Data Protection", "Endpoint Security", or "General".
9. `enforcement_level`: Select ONE depending on severity context: "Block", "Warn", or "Audit".
10. `scope`: Determine the scope (e.g., "Global", "S3 Buckets", "External APIs", "User Passwords").
11. `originating_policy_document`: Provide a placeholder like "Document", we assign the real path internally.

Document Text:
{text}
"""
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config={
                'response_mime_type': 'application/json',
                'response_schema': list[schema_class],
            },
        )
        return response.parsed or []


class OpenAIProvider(BaseLLMProvider):
    def extract_guardrails(self, text: str, schema_class: type[BaseModel]) -> list[BaseModel]:
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here":
            raise ValueError("OPENAI_API_KEY is not valid.")
            
        # Pydantic structured JSON formatting wrapper
        class DynamicRootWrapper(BaseModel):
            guardrails: list[schema_class]
            
        client = openai.OpenAI(api_key=api_key)
        
        system_prompt = """
You are an expert technical document and policy analyst. Your job is to parse this document and extract granular, actionable engineering guardrails.

CRITICAL INSTRUCTIONS:
1. ONLY extract DIGITAL security policies and guardrails (e.g., password length, TLS versions, encryption algorithms, API standards).
2. DISCARD ALL PHYSICAL security policies (e.g., keycards, cameras, doors, physical server room access).
3. If a policy contains multiple technical constraints, extract them as separate, fine-grained guardrails.
4. `name`: A clear, specific title for the guardrail.
5. `intent`: The absolute "why" behind the constraint (business or security value).
6. `definition`: The strict technical bounds (e.g., exact length, nullable flags, regex strings, cipher names).
7. `business_rules`: Describe the overarching business logic mapping to the definition.
8. `category`: Select ONE: "IAM", "Networking", "Cryptography", "Data Protection", "Endpoint Security", or "General".
9. `enforcement_level`: Select ONE depending on severity context: "Block", "Warn", or "Audit".
10. `scope`: Determine the scope (e.g., "Global", "S3 Buckets", "External APIs", "User Passwords").
11. `originating_policy_document`: Provide a placeholder like "Document", we assign the real path internally.
"""

        response = client.beta.chat.completions.parse(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Document Text:\n{text}"}
            ],
            response_format=DynamicRootWrapper
        )
        
        return response.choices[0].message.parsed.guardrails


def get_llm_provider() -> BaseLLMProvider:
    provider_name = os.environ.get("LLM_PROVIDER", "gemini").lower()
    
    if provider_name == "openai":
        return OpenAIProvider()
    elif provider_name == "gemini":
        return GeminiProvider()
    else:
        print(f"Warning: Unknown provider '{provider_name}'. Falling back to Gemini.")
        return GeminiProvider()
