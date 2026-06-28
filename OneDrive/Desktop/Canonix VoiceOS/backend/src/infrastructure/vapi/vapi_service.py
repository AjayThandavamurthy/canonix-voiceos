import httpx
import logging
import uuid
from typing import List, Dict, Optional
from src.infrastructure.config import settings

logger = logging.getLogger(__name__)

class VapiService:
    """
    Infrastructure service to interact with the Vapi REST API.
    Supports a mock mode if VAPI_API_KEY is not set or set to 'mock_vapi_key'.
    """
    def __init__(self):
        self.api_key = settings.VAPI_API_KEY
        self.base_url = settings.VAPI_BASE_URL.rstrip('/')
        self.is_mock = self.api_key == "mock_vapi_key" or not self.api_key

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def _format_voice_provider(self, provider: Optional[str]) -> str:
        if not provider:
            return "11labs"
        prov = provider.lower().strip()
        if prov == "elevenlabs":
            return "11labs"
        return prov

    def _build_system_prompt(self, system_prompt: Optional[str], documents: List[Dict]) -> str:
        prompt = system_prompt or "You are a helpful AI assistant."
        if documents:
            doc_info = "\n\n[Knowledge Base Documents]\n" + "\n".join(
                [f"- {doc['original_filename']} (Type: {doc['content_type']}, Size: {doc['file_size']} bytes)" for doc in documents]
            )
            prompt += doc_info
        return prompt

    def create_assistant(
        self,
        name: str,
        system_prompt: Optional[str],
        voice_provider: Optional[str],
        voice_id: Optional[str],
        language: Optional[str],
        documents: List[Dict]
    ) -> str:
        """Create a Vapi assistant and return its ID."""
        if self.is_mock:
            mock_id = f"vapi-mock-assistant-{uuid.uuid4()}"
            logger.info(f"[Vapi MOCK] Created assistant: {name}. ID: {mock_id}")
            return mock_id

        payload = {
            "name": name,
            "model": {
                "provider": "openai",
                "model": "gpt-4o",
                "messages": [
                    {
                        "role": "system",
                        "content": self._build_system_prompt(system_prompt, documents)
                    }
                ]
            },
            "voice": {
                "provider": self._format_voice_provider(voice_provider),
                "voiceId": voice_id or "rachel"
            }
        }

        try:
            with httpx.Client() as client:
                response = client.post(
                    f"{self.base_url}/assistant",
                    headers=self._get_headers(),
                    json=payload,
                    timeout=10.0
                )
                if response.status_code in (200, 201):
                    return response.json().get("id")
                else:
                    logger.warning(f"Vapi API error: {response.text}. Falling back to mock assistant ID.")
                    return f"vapi-mock-fallback-{uuid.uuid4()}"
        except Exception as e:
            logger.error(f"Vapi API exception: {e}. Falling back to mock assistant ID.")
            return f"vapi-mock-fallback-{uuid.uuid4()}"

    def update_assistant(
        self,
        vapi_assistant_id: str,
        name: str,
        system_prompt: Optional[str],
        voice_provider: Optional[str],
        voice_id: Optional[str],
        language: Optional[str],
        documents: List[Dict]
    ) -> bool:
        """Update an existing Vapi assistant."""
        if self.is_mock or vapi_assistant_id.startswith("vapi-mock"):
            logger.info(f"[Vapi MOCK] Updated assistant {vapi_assistant_id}: {name}")
            return True

        payload = {
            "name": name,
            "model": {
                "provider": "openai",
                "model": "gpt-4o",
                "messages": [
                    {
                        "role": "system",
                        "content": self._build_system_prompt(system_prompt, documents)
                    }
                ]
            },
            "voice": {
                "provider": self._format_voice_provider(voice_provider),
                "voiceId": voice_id or "rachel"
            }
        }

        try:
            with httpx.Client() as client:
                response = client.patch(
                    f"{self.base_url}/assistant/{vapi_assistant_id}",
                    headers=self._get_headers(),
                    json=payload,
                    timeout=10.0
                )
                if response.status_code in (200, 204):
                    return True
                else:
                    logger.warning(f"Vapi API error updating assistant: {response.text}.")
                    return False
        except Exception as e:
            logger.error(f"Vapi API exception updating assistant: {e}.")
            return False

    def delete_assistant(self, vapi_assistant_id: str) -> bool:
        """Delete an assistant from Vapi."""
        if self.is_mock or vapi_assistant_id.startswith("vapi-mock"):
            logger.info(f"[Vapi MOCK] Deleted assistant: {vapi_assistant_id}")
            return True

        try:
            with httpx.Client() as client:
                response = client.delete(
                    f"{self.base_url}/assistant/{vapi_assistant_id}",
                    headers=self._get_headers(),
                    timeout=10.0
                )
                if response.status_code in (200, 204):
                    return True
                else:
                    logger.warning(f"Vapi API error deleting assistant: {response.text}.")
                    return False
        except Exception as e:
            logger.error(f"Vapi API exception deleting assistant: {e}.")
            return False
