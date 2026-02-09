from fastapi import FastAPI
from .database import engine
from .models import Base
from .routes import router

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Management System")

app.include_router(router)
