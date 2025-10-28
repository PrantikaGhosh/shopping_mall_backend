# main.py
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# import the models package so SQLAlchemy sees them
import app.models

from app.core.database import init_db, engine, Base

from app.endpoints.user import router as user_router
from app.endpoints.inventory import router as inv_router
from app.endpoints.reports import router as reports_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    init_db()
    Base.metadata.create_all(bind=engine)
    logging.getLogger(__name__).info("✅ All tables are created/validated")
    yield
    # shutdown (if you ever need cleanup, add here)

app = FastAPI(
    title="Shopping Mall Backend",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],  
)

@app.get("/")
def root():
    return {"message": "Shopping Mall Backend API running"}

app.include_router(user_router, prefix="/user", tags=["User"])
app.include_router(inv_router, prefix="/inventory", tags=["Inventory"])
app.include_router(reports_router, prefix="/reports", tags=["Reports"])

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=3013
        # no reload=True here; to use reload, instead run:
        # uvicorn main:app --reload --port 3013
    )
