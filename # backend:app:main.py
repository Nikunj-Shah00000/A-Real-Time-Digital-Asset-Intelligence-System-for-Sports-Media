# backend/app/main.py
"""
Digital Asset Intelligence System - Backend API
FastAPI application with WebSocket support for real-time monitoring
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from contextlib import asynccontextmanager
import asyncio
from typing import List, Dict, Optional
import uuid
from datetime import datetime, timedelta

from app.core.config import settings
from app.core.database import engine, SessionLocal
from app.models import Base, Asset, Infringement, WatermarkLog, AttributionRecord
from app.services.watermark_service import WatermarkService
from app.services.fingerprint_service import FingerprintService
from app.services.takedown_service import TakedownService
from app.services.blockchain_service import BlockchainService
from app.services.anomaly_detector import AnomalyDetector
from app.api.routes import assets, infringements, analytics, webhooks

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    # Startup
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created")
    print("🚀 Digital Asset Intelligence System Online")
    yield
    # Shutdown
    print("👋 Shutting down...")

app = FastAPI(
    title="SPECTRA AI - Digital Asset Intelligence API",
    description="Protect sports media with AI watermarking, content DNA, and autonomous takedown",
    version="2.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(assets.router, prefix="/api/v1/assets", tags=["Assets"])
app.include_router(infringements.router, prefix="/api/v1/infringements", tags=["Infringements"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(webhooks.router, prefix="/api/v1/webhooks", tags=["Webhooks"])

# WebSocket manager for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_json({"status": "connected", "timestamp": datetime.now().isoformat()})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/")
async def root():
    return {
        "service": "SPECTRA AI - Digital Asset Intelligence",
        "version": "2.0.0",
        "status": "operational",
        "endpoints": ["/api/v1/assets", "/api/v1/infringements", "/api/v1/analytics", "/ws/live"]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}