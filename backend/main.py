import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="HCP CRM API", version="1.0.0")

# CORS — allow all origins so Vercel/any frontend works
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Import routers AFTER app creation to avoid circular import crashes ──
from routers import interactions, chat
from models.database import engine, Base

app.include_router(interactions.router, prefix="/api/interactions", tags=["interactions"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])

@app.on_event("startup")
def startup():
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables ready.")
    except Exception as e:
        # Log but don't crash — lets /health endpoint report the issue
        print(f"❌ DB init error: {e}")

@app.get("/")
def root():
    return {"status": "ok", "message": "HCP CRM API is running ✅"}

@app.get("/health")
def health():
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected ✅"}
    except Exception as e:
        return {"status": "ok", "database": f"error: {str(e)}"}
