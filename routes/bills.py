from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from fastapi_utils.cbv import cbv
from pydantic import BaseModel

from services.bills import BillService, bill_service_provider
from data.models import Bill


router = APIRouter(prefix="/bills", tags=["bills"])


class BillCreateBody(BaseModel):
    customer_id: int
    document_id: int
    equipment_number: str


@cbv(router)
class BillsController:
    def __init__(self, bill_service: BillService = Depends(bill_service_provider)):
        self.bill_service = bill_service

    @router.post("/", response_model=Bill)
    async def create_bill(self, body: BillCreateBody):
        try:
            return self.bill_service.create_bill(
                customer_id=body.customer_id,
                document_id=body.document_id,
                equipment_number=body.equipment_number,
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @router.get("/{bill_id}", response_model=Bill)
    async def get_bill(self, bill_id: int):
        bill = self.bill_service.get_bill(bill_id)
        if not bill:
            raise HTTPException(status_code=404, detail="Bill not found")
        return bill

    @router.get("/", response_model=list[Bill])
    async def get_bills(self, skip: int = 0, limit: int = 100):
        return self.bill_service.get_bills(skip=skip, limit=limit)

    @router.post("/{bill_id}/issue")
    async def issue_bill(self, bill_id: int):
        try:
            pdf_bytes = self.bill_service.issue_bill_pdf(bill_id)
            return StreamingResponse(
                iter([pdf_bytes]),
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f"attachment; filename=bill-{bill_id}.pdf"
                },
            )
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))
