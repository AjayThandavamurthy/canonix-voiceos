from abc import ABC, abstractmethod
from typing import Dict, Any

class VoiceProvider(ABC):
    @abstractmethod
    def create_assistant(self, config: Dict[str, Any]) -> str:
        pass
        
    @abstractmethod
    def start_call(self, to_number: str, from_number: str, config: Dict[str, Any]) -> Dict[str, Any]:
        pass

    @abstractmethod
    def parse_webhook_event(self, request_body: dict) -> Dict[str, Any]:
        pass
        
    @abstractmethod
    def generate_dynamic_config(self, canonix_context: Dict[str, Any]) -> Dict[str, Any]:
        pass
