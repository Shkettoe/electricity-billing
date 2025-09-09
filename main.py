from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from data.settings import settings
from data import db
from routes import customers, documents, bills
from starlette.staticfiles import StaticFiles


# TODO **MIGRATIONS**
@asynccontextmanager
async def lifespan(app: FastAPI):
    db.create_db_and_tables()
    yield


app = FastAPI(
    title="Elektro obračun",
    description="API za generiranje računov za električno energijo",
    version="0.1.0",
    # lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router, prefix="/api")
app.include_router(bills.router, prefix="/api")
app.include_router(customers.router, prefix="/api")


@app.get("/api/test")
async def test():
    return {"message": "Hello World"}


app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="frontend")
