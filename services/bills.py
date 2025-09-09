from typing import Optional

import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML
from sqlmodel import select

from data.db import SessionDependency
from data.models import Bill, BillStatus, Customer, Document
from utils.constants import DATE_AND_TIME, ENERGY, DYNAMIC_COST
from utils.helpers import dataframe_from_csv


class BillCreate:
    def __init__(self, customer_id: int, document_id: int):
        self.customer_id = customer_id
        self.document_id = document_id


class BillService:
    def __init__(self, session: SessionDependency):
        self.session = session
        self.env = Environment(
            loader=FileSystemLoader("templates"),
            autoescape=select_autoescape(["html", "xml"]),
        )

    def _get_customer(self, customer_id: int) -> Optional[Customer]:
        statement = select(Customer).where(Customer.id == customer_id)
        return self.session.exec(statement).first()

    def _get_document(self, document_id: int) -> Optional[Document]:
        statement = select(Document).where(Document.id == document_id)
        return self.session.exec(statement).first()

    def get_bill(self, bill_id: int) -> Optional[Bill]:
        statement = select(Bill).where(Bill.id == bill_id)
        return self.session.exec(statement).first()

    def get_bills(self, skip: int = 0, limit: int = 100) -> list[Bill]:
        statement = select(Bill).offset(skip).limit(limit)
        return self.session.exec(statement).all()

    def create_bill(
        self, customer_id: int, document_id: int, equipment_number: str
    ) -> Bill:
        customer = self._get_customer(customer_id)
        if not customer:
            raise ValueError("Customer not found")

        document = self._get_document(document_id)
        if not document:
            raise ValueError("Document not found")

        df = dataframe_from_csv(document.content)

        if df.empty:
            raise ValueError("Document has no valid data to generate a bill")

        amount = float((df[ENERGY] * df[DYNAMIC_COST]).sum())
        from_date = pd.to_datetime(df[DATE_AND_TIME].min()).to_pydatetime()
        to_date = pd.to_datetime(df[DATE_AND_TIME].max()).to_pydatetime()

        bill = Bill(
            customer_id=customer_id,
            document_id=document_id,
            equipment_number=equipment_number,
            amount=amount,
            # TODO fix the timezone shenanigans
            from_date=from_date,
            to_date=to_date,
            status=BillStatus.PENDING,
        )

        self.session.add(bill)
        self.session.commit()
        self.session.refresh(bill)
        return bill

    def issue_bill_pdf(self, bill_id: int) -> bytes:
        bill = self.get_bill(bill_id)
        if not bill:
            raise ValueError("Bill not found")

        customer = self._get_customer(bill.customer_id)
        document = self._get_document(bill.document_id)

        template = self.env.get_template("invoice_template.html")
        issued_at = (
            pd.Timestamp.utcnow()
            .tz_convert("Europe/Ljubljana")
            .strftime("%Y-%m-%d %H:%M")
        )
        billing_month = pd.Timestamp(bill.from_date).strftime("%B %Y")
        payment_deadline = pd.Timestamp(bill.to_date).tz_localize(None) + pd.Timedelta(
            days=15
        )
        payment_deadline = payment_deadline.strftime("%Y-%m-%d")

        html_content = template.render(
            bill={
                "id": bill.id,
                "amount": bill.amount,
                "from_date": bill.from_date,
                "to_date": bill.to_date,
                "status": bill.status.value,
                "equipment_number": getattr(bill, "equipment_number", None),
            },
            customer={
                "id": customer.id if customer else None,
                "name": customer.name if customer else None,
                "address": customer.address if customer else None,
            },
            document={
                "id": document.id if document else None,
                "filename": document.filename if document else None,
            },
            issued_at=issued_at,
            billing_month=billing_month,
            payment_deadline=payment_deadline,
        )

        pdf_bytes = HTML(string=html_content).write_pdf()

        # Optionally update status to ISSUED
        bill.status = BillStatus.ISSUED
        self.session.add(bill)
        self.session.commit()

        return pdf_bytes


def bill_service_provider(session: SessionDependency) -> BillService:
    return BillService(session)
