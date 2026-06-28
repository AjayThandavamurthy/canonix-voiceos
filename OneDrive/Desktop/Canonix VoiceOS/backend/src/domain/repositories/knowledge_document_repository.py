import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from src.domain.models.knowledge_document import KnowledgeDocument

class KnowledgeDocumentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, document_id: uuid.UUID) -> Optional[KnowledgeDocument]:
        """Retrieve a knowledge document by its unique identifier."""
        return self.db.query(KnowledgeDocument).filter(KnowledgeDocument.id == document_id).first()

    def create(self, organization_id: uuid.UUID, agent_id: uuid.UUID, document_data: dict) -> KnowledgeDocument:
        """Create a new knowledge document record in the database."""
        db_doc = KnowledgeDocument(
            organization_id=organization_id,
            agent_id=agent_id,
            **document_data
        )
        self.db.add(db_doc)
        self.db.commit()
        self.db.refresh(db_doc)
        return db_doc

    def list_by_agent(self, agent_id: uuid.UUID) -> List[KnowledgeDocument]:
        """List all knowledge documents belonging to a specific agent."""
        return self.db.query(KnowledgeDocument).filter(KnowledgeDocument.agent_id == agent_id).all()

    def update(self, document_id: uuid.UUID, document_data: dict) -> Optional[KnowledgeDocument]:
        """Update an existing knowledge document record."""
        db_doc = self.get_by_id(document_id)
        if not db_doc:
            return None
            
        for key, value in document_data.items():
            setattr(db_doc, key, value)
            
        self.db.commit()
        self.db.refresh(db_doc)
        return db_doc

    def delete(self, document_id: uuid.UUID) -> bool:
        """Delete a knowledge document record from the database."""
        db_doc = self.get_by_id(document_id)
        if not db_doc:
            return False
            
        self.db.delete(db_doc)
        self.db.commit()
        return True
