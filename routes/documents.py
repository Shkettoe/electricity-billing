from fastapi import APIRouter, Depends, UploadFile
from fastapi_utils.cbv import cbv
from data.models import Document
from services.documents import DocumentService, document_service_provider


router = APIRouter(prefix="/documents", tags=["documents"])


@cbv(router)
class DocumentController:
    def __init__(
        self, document_service: DocumentService = Depends(document_service_provider)
    ):
        self.document_service = document_service

    @router.post("/")
    async def create_document(self, document: UploadFile):
        return self.document_service.create_document(document)

    @router.get("/{document_id}")
    async def get_document(self, document_id: int):
        return self.document_service.get_document(document_id)

    @router.get("/", response_model=list[Document])
    async def get_documents(self, skip: int = 0, limit: int = 100):
        return self.document_service.get_documents(skip=skip, limit=limit)
