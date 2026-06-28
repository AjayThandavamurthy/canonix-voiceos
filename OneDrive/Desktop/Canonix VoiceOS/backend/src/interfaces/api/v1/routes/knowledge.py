from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from typing import List
import uuid
import os

from src.interfaces.api.dependencies import get_knowledge_document_service, get_active_organization_id
from src.application.services.knowledge_document_service import KnowledgeDocumentService
from src.interfaces.api.v1.schemas.knowledge_document import (
    KnowledgeDocumentUpdate,
    KnowledgeDocumentResponse,
)

router = APIRouter()

MAX_FILE_SIZE = 25 * 1024 * 1024 # 25 MB
ALLOWED_TYPES = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain"
]

UPLOAD_DIR = os.path.join(os.getcwd(), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/agents/{agent_id}/knowledge", response_model=KnowledgeDocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_agent_document(
    agent_id: uuid.UUID,
    file: UploadFile = File(...),
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: KnowledgeDocumentService = Depends(get_knowledge_document_service),
):
    """Upload and save a knowledge document for an AI agent."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )

    # Validate file type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{file.content_type}'. Allowed: PDF, DOCX, TXT.",
        )

    # Read file content to validate size and save
    try:
        contents = await file.read()
        file_size = len(contents)
        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds maximum limit of 25 MB.",
            )

        # Generate unique stored filename
        file_ext = os.path.splitext(file.filename)[1]
        stored_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, stored_filename)

        # Write to disk
        with open(file_path, "wb") as f:
            f.write(contents)

        doc_data = {
            "original_filename": file.filename,
            "stored_filename": stored_filename,
            "content_type": file.content_type,
            "file_size": file_size,
            "file_path": file_path,
            "name": file.filename,
            "status": "active",
        }

        return service.create_document(organization_id=org_id, agent_id=agent_id, document_data=doc_data)

    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not save document: {str(e)}",
        )


@router.get("/agents/{agent_id}/knowledge", response_model=List[KnowledgeDocumentResponse])
def get_agent_documents(
    agent_id: uuid.UUID,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: KnowledgeDocumentService = Depends(get_knowledge_document_service),
):
    """Retrieve all knowledge documents belonging to an AI agent."""
    try:
        return service.list_documents(agent_id=agent_id, organization_id=org_id)
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


@router.patch("/knowledge/{document_id}", response_model=KnowledgeDocumentResponse)
def update_document_metadata(
    document_id: uuid.UUID,
    payload: KnowledgeDocumentUpdate,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: KnowledgeDocumentService = Depends(get_knowledge_document_service),
):
    """Update details of a knowledge document."""
    try:
        data = payload.model_dump(exclude_unset=True)
        doc = service.update_document(document_id=document_id, organization_id=org_id, document_data=data)
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Knowledge document not found",
            )
        return doc
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


@router.delete("/knowledge/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: uuid.UUID,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: KnowledgeDocumentService = Depends(get_knowledge_document_service),
):
    """Delete a knowledge document and remove its file from disk."""
    try:
        # Retrieve the document details to find the file path
        doc = service.get_document(document_id=document_id, organization_id=org_id)
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Knowledge document not found",
            )

        # Delete from database
        success = service.delete_document(document_id=document_id, organization_id=org_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Knowledge document not found",
            )

        # Remove from physical disk
        if os.path.exists(doc.file_path):
            try:
                os.remove(doc.file_path)
            except Exception as e:
                # Log error but don't fail the API call since database deletion succeeded
                print(f"Error removing file {doc.file_path} from disk: {e}")

    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
