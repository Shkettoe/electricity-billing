from fastapi import UploadFile
from pydantic import BaseModel
from sqlmodel import select
from data.db import SessionDependency
from data.models import Document, DocumentStatus
from utils.constants import DEFAULT_DECIMAL, DEFAULT_DELIMITER
from utils.helpers import process_document


class CreateDocument(BaseModel):
    filename: str
    content: str


class DocumentService:
    def __init__(self, session: SessionDependency):
        self.session = session

    def create_document(self, document: UploadFile):
        content = process_document(document)
        new_document = Document(
            filename=document.filename,
            content=content.to_csv(
                index=False, sep=DEFAULT_DELIMITER, decimal=DEFAULT_DECIMAL
            ),
            status=DocumentStatus.PROCESSED,
        )
        self.session.add(new_document)
        self.session.commit()
        self.session.refresh(new_document)
        return new_document

    def get_document(self, document_id: int) -> Document | None:
        statement = select(Document).where(
            Document.id == document_id, Document.deleted_at.is_(None)
        )
        return self.session.exec(statement).first()

    def get_documents(self, skip: int = 0, limit: int = 100) -> list[Document]:
        statement = select(Document).offset(skip).limit(limit)
        return self.session.exec(statement).all()


def document_service_provider(session: SessionDependency) -> DocumentService:
    return DocumentService(session)
