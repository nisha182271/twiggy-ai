
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers.preferences import router as preferences_router
from backend.routers.chat import router as chat_router
from backend.routers.cart import router as cart_router
from backend.routers.catalog import router as catalog_router
from backend.routers.orders import router as orders_router
from backend.routers.delivery import router as delivery_router

app = FastAPI(
    title="Twiggy AI",
    description="AI-powered food ordering and restaurant assistance platform",
    version="1.0.0",
)

frontend_origin = os.getenv("FRONTEND_ORIGIN", "")

allowed_origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
]

if frontend_origin:
    allowed_origins.extend(
        origin.strip()
        for origin in frontend_origin.split(",")
        if origin.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(catalog_router)
app.include_router(chat_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(delivery_router)
app.include_router(preferences_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy AI!",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Twiggy AI",
    }
