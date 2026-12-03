
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.routers import auth, projects, tasks
from app.routers.dashboard import router as dashboard_router
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(
    title="Project Management Platform",
    description="Project and task management with JWT authentication and PBAC authorization.",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(dashboard_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Project Management Platform",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-test")
def database_test(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"message": "MySQL connected successfully!"}
