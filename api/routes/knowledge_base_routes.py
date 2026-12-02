
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, Request, UploadFile, status

from api.schemas import (
    KnowledgeBaseUploadResponse,
    KnowledgeBaseDocumentListResponse,
    KnowledgeBaseDocumentResponse,
    AskKnowledgeBaseRequest,
    AskKnowledgeBaseResponse,
    KnowledgeBaseDeleteResponse,
)

router = APIRouter(
    prefix="/api/knowledge-base",
    tags=["Personal Knowledge Base"],
)

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post(
    "/upload",
    response_model=KnowledgeBaseUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    request: Request,
    file: UploadFile = File(...),
):
    service = request.app.state.knowledge_base_service

    filename = Path(file.filename or "").name

    if not filename:
        raise HTTPException(400, "Filename is required.")

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            400,
            "Only PDF, TXT, and Markdown files are supported.",
        )

    file_path = service.documents_dir / filename

    if file_path.exists() or any(
        doc["source"] == filename
        for doc in service.list_documents()
    ):
        raise HTTPException(409, "This document already exists.")

    total_size = 0

    try:
        with file_path.open("wb") as destination:
            while True:
                chunk = file.file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        413,
                        "File size must not exceed 10 MB.",
                    )

                destination.write(chunk)

        if total_size == 0:
            raise HTTPException(400, "Uploaded file is empty.")

        result = service.ingest_document(file_path)

        return KnowledgeBaseUploadResponse(**result)

    except HTTPException:
        file_path.unlink(missing_ok=True)
        raise

    except Exception as exc:
        service.vector_store.delete_document(filename)
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            500,
            f"Document ingestion failed: {str(exc)}",
        ) from exc

    finally:
        file.file.close()


@router.get(
    "/documents",
    response_model=KnowledgeBaseDocumentListResponse,
)
def list_documents(request: Request):
    service = request.app.state.knowledge_base_service
    documents = service.list_documents()

    return {
        "documents": documents,
        "total_documents": len(documents),
    }


@router.delete(
    "/documents/{filename}",
    response_model=KnowledgeBaseDeleteResponse,
)
def delete_document(filename: str, request: Request):
    service = request.app.state.knowledge_base_service

    try:
        deleted_chunks = service.delete_document(filename)

        if deleted_chunks == 0:
            raise HTTPException(404, "Document not found.")

        return KnowledgeBaseDeleteResponse(
            source=filename,
            deleted_chunks=deleted_chunks,
            message="Document deleted successfully.",
        )

    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post(
    "/ask",
    response_model=AskKnowledgeBaseResponse,
)
def ask_knowledge_base(
    payload: AskKnowledgeBaseRequest,
    request: Request,
):
    service = request.app.state.knowledge_base_service

    try:
        result = service.ask(
            question=payload.question,
            top_k=payload.top_k,
        )

        return AskKnowledgeBaseResponse(**result)

    except Exception as exc:
        raise HTTPException(
            500,
            f"Knowledge Base query failed: {str(exc)}",
        ) from exc
