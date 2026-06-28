from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass
        
    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def validate(self, org_id: str, payload: Dict[str, Any]) -> bool:
        pass
        
    @abstractmethod
    def execute(self, org_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        pass
        
    def rollback(self, org_id: str, payload: Dict[str, Any]) -> bool:
        return True # Optional implementation
        
    @abstractmethod
    def get_definition(self) -> Dict[str, Any]:
        # JSON Schema for LLM
        pass
