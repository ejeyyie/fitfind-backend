from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime, timedelta, timezone
import os
import json

app = FastAPI(
    title="FitFind API",
    description="Sport Lobby Matching Backend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_cors_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

@app.options("/{rest_of_path:path}")
async def preflight_handler(rest_of_path: str):
    return JSONResponse(
        content={},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        }
    )


# ── FIREBASE INIT ─────────────────────────────────────────────────────────────
def init_firebase():
    if not firebase_admin._apps:
        key = os.environ.get("FIREBASE_KEY")
        if key:
            key_dict = json.loads(key)
            cred = credentials.Certificate(key_dict)
        else:
            cred = credentials.Certificate(KEY)
        firebase_admin.initialize_app(cred)
    return firestore.client()

db = init_firebase()

# ── INCLUDE ROUTERS ───────────────────────────────────────────────────────────
from auth import router as auth_router
from player_matching import router as player_matching_router
from facility_recommender import router as facility_router

app.include_router(auth_router)
app.include_router(player_matching_router)
app.include_router(facility_router)

# ── ROOT ──────────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "app":       "FitFind API",
        "version":   "1.0.0",
        "status":    "running",
        "endpoints": ["/register", "/login", "/create-lobby", "/find-lobbies", "/lobbies", "/delete-expired"]
    }