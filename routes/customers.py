from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from data.models import Customer
from services.customers import CustomerService, customer_service_provider
from fastapi_utils.cbv import cbv


router = APIRouter(
    prefix="/customers",
    tags=["customers"],
)


class CustomerCreate(BaseModel):
    name: str
    address: str


class CustomerUpdate(BaseModel):
    name: str | None = None
    address: str | None = None


@cbv(router)
class CustomerController:
    def __init__(
        self, customer_service: CustomerService = Depends(customer_service_provider)
    ):
        self.customer_service = customer_service

    @router.post("/", response_model=Customer)
    async def create_customer(self, customer_data: CustomerCreate):
        return self.customer_service.create_customer(
            name=customer_data.name, address=customer_data.address
        )

    @router.get("/{customer_id}", response_model=Customer)
    async def get_customer(self, customer_id: int):
        customer = self.customer_service.get_customer(customer_id=customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer

    @router.get("/", response_model=list[Customer])
    async def get_customers(self, skip: int = 0, limit: int = 100):
        return self.customer_service.get_customers(skip=skip, limit=limit)

    @router.put("/{customer_id}", response_model=Customer)
    async def update_customer(self, customer_id: int, customer_data: CustomerUpdate):
        customer = self.customer_service.update_customer(
            customer_id=customer_id,
            name=customer_data.name,
            address=customer_data.address,
        )
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer

    @router.delete("/{customer_id}")
    async def delete_customer(self, customer_id: int):
        success = self.customer_service.delete_customer(customer_id=customer_id)
        if not success:
            raise HTTPException(status_code=404, detail="Customer not found")
        return {"message": "Customer deleted successfully"}
