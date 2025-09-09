from datetime import datetime
import enum
from typing import List, Optional
from sqlmodel import Column, Relationship, SQLModel, Field, Enum
from sqlalchemy import func


class DocumentStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    ERROR = "error"


class BillStatus(str, enum.Enum):
    PENDING = "pending"
    ISSUED = "issued"
    CANCELLED = "cancelled"


class AbstractBaseModel(SQLModel):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(
        default_factory=datetime.now, sa_column_kwargs={"server_default": func.now()}
    )
    updated_at: datetime = Field(
        default_factory=datetime.now,
        sa_column_kwargs={"server_default": func.now(), "onupdate": func.now()},
    )
    deleted_at: Optional[datetime] = Field(default=None)


class Customer(AbstractBaseModel, table=True):
    __tablename__ = "customer"

    name: str = Field(index=True)
    address: str = Field()

    bills: List["Bill"] = Relationship(
        back_populates="customer",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class Document(AbstractBaseModel, table=True):
    __tablename__ = "document"

    filename: str = Field(index=True)
    content: str
    status: DocumentStatus = Field(
        default=DocumentStatus.PENDING, sa_column=Column(Enum(DocumentStatus))
    )

    bills: List["Bill"] = Relationship(
        back_populates="document",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class Bill(AbstractBaseModel, table=True):
    __tablename__ = "bill"

    customer_id: int = Field(foreign_key="customer.id", index=True)
    document_id: int = Field(foreign_key="document.id", index=True)

    amount: float = Field(ge=0.0)
    equipment_number: str = Field()
    from_date: datetime = Field(index=True)
    to_date: datetime = Field(index=True)
    status: BillStatus = Field(
        default=BillStatus.PENDING, sa_column=Column(Enum(BillStatus))
    )

    customer: Optional[Customer] = Relationship(back_populates="bills")
    document: Document = Relationship(back_populates="bills")
