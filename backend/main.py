import os
from pathlib import Path

from dotenv import load_dotenv

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel

from backend import state

from backend.models import (
    LearningEvent,
    EventResult,
)

from backend.services.gamification import (
    process_event,
)

from backend.services.novu import (
    trigger_notification,
    register_fcm_token,
)

from backend.services.oasis import (
    send_event,
)


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()


# ============================================================
# APPLICATION
# ============================================================

app = FastAPI(
    title="OASIS + Novu Gamification Demo"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_methods=["*"],

    allow_headers=["*"],
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"


# ============================================================
# STATIC FRONTEND
# ============================================================

app.mount(
    "/frontend",
    StaticFiles(
        directory=FRONTEND_DIR
    ),
    name="frontend",
)


# ============================================================
# FRONTEND HOME PAGE
# ============================================================

@app.get("/")
async def serve_frontend():

    return FileResponse(
        FRONTEND_DIR / "index.html"
    )


# ============================================================
# FIREBASE CONFIG
# ============================================================
#
# These are Firebase WEB configuration values.
#
# They are intended to be available to the browser.
#
# IMPORTANT:
# Do NOT put Novu API keys, Twilio auth tokens,
# database passwords, etc. here.
#
# ============================================================

@app.get("/api/firebase-config")
async def get_firebase_config():

    return {
        "apiKey": os.getenv(
            "FIREBASE_API_KEY"
        ),

        "authDomain": os.getenv(
            "FIREBASE_AUTH_DOMAIN"
        ),

        "projectId": os.getenv(
            "FIREBASE_PROJECT_ID"
        ),

        "storageBucket": os.getenv(
            "FIREBASE_STORAGE_BUCKET"
        ),

        "messagingSenderId": os.getenv(
            "FIREBASE_MESSAGING_SENDER_ID"
        ),

        "appId": os.getenv(
            "FIREBASE_APP_ID"
        ),

        "measurementId": os.getenv(
            "FIREBASE_MEASUREMENT_ID"
        ),

        "vapidKey": os.getenv(
            "FIREBASE_VAPID_KEY"
        ),
    }


# ============================================================
# FIREBASE MESSAGING SERVICE WORKER
# ============================================================
#
# Browser expects:
#
# http://127.0.0.1:8000/firebase-messaging-sw.js
#
# Actual file:
#
# frontend/firebase-messaging-sw.js
#
# ============================================================

@app.get(
    "/firebase-messaging-sw.js"
)
async def firebase_messaging_sw():

    return FileResponse(
        FRONTEND_DIR /
        "firebase-messaging-sw.js",

        media_type="application/javascript",
    )


# ============================================================
# GET GAMIFICATION STATE
# ============================================================

@app.get("/api/state")
async def get_demo_state():

    return state.get_state()


# ============================================================
# RESET GAMIFICATION STATE
# ============================================================

@app.post("/api/reset")
async def reset():

    state.reset()

    return state.get_state()


# ============================================================
# CREATE GAMIFICATION EVENT
# ============================================================

@app.post(
    "/api/events",
    response_model=EventResult,
)
async def create_event(
    event: LearningEvent
):

    # --------------------------------------------------------
    # 1. Process gamification
    # --------------------------------------------------------

    xp, badges = await process_event(
        event.event_type,
        event.item_name,
    )


    # --------------------------------------------------------
    # 2. Send event to OASIS
    # --------------------------------------------------------

    oasis_ok, oasis_message = await send_event(

        user_id=event.user_id,

        event_type=event.event_type,

        item_name=event.item_name,
    )


    # --------------------------------------------------------
    # 3. Trigger Novu workflow
    # --------------------------------------------------------

    novu_ok, novu_message = (
        await trigger_notification(

            user_id=event.user_id,

            event_type=event.event_type,

            item_name=event.item_name,

            xp=xp,

            badges=badges,
        )
    )


    # --------------------------------------------------------
    # 4. Combine integration messages
    # --------------------------------------------------------

    messages = [
        oasis_message,
        novu_message,
    ]


    # --------------------------------------------------------
    # 5. Return result
    # --------------------------------------------------------

    return EventResult(

        event_type=event.event_type,

        xp_earned=xp,

        total_xp=
            state.get_state()["xp"],

        badges=badges,

        notification_attempted=
            novu_ok,

        oasis_attempted=
            oasis_ok,

        messages=messages,
    )


# ============================================================
# PUSH TOKEN REQUEST MODEL
# ============================================================

class PushTokenRequest(BaseModel):

    user_id: str

    token: str


# ============================================================
# REGISTER FCM TOKEN WITH NOVU
# ============================================================

@app.post(
    "/api/push-token"
)
async def register_push_token(
    request: PushTokenRequest
):

    success, message = (
        await register_fcm_token(

            user_id=
                request.user_id,

            token=
                request.token,
        )
    )


    return {

        "success":
            success,

        "message":
            message,
    }