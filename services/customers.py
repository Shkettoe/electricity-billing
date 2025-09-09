from datetime import datetime
from sqlmodel import select
from data.db import SessionDependency
from data.models import Customer


class CustomerService:
    def __init__(self, session: SessionDependency):
        self.session = session

    def create_customer(self, name: str, address: str) -> Customer:
        customer = Customer(name=name, address=address)
        self.session.add(customer)
        self.session.commit()
        self.session.refresh(customer)
        return customer

    def get_customer(self, customer_id: int) -> Customer | None:
        statement = select(Customer).where(
            Customer.id == customer_id, Customer.deleted_at.is_(None)
        )
        return self.session.exec(statement).first()

    def get_customers(self, skip: int = 0, limit: int = 100) -> list[Customer]:
        statement = select(Customer).offset(skip).limit(limit)
        return self.session.exec(statement).all()

    def update_customer(
        self,
        customer_id: int,
        name: str = None,
        address: str = None,
    ) -> Customer | None:
        customer = self.get_customer(customer_id)
        if not customer:
            return None

        if name is not None:
            customer.name = name

        if address is not None:
            customer.address = address

        self.session.add(customer)
        self.session.commit()
        self.session.refresh(customer)
        return customer

    def delete_customer(self, customer_id: int) -> bool:
        customer = self.get_customer(customer_id)
        if not customer:
            return False
        customer.deleted_at = datetime.now()
        self.session.add(customer)
        self.session.commit()
        return True


def customer_service_provider(session: SessionDependency) -> CustomerService:
    return CustomerService(session)
