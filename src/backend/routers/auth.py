"""
Authentication endpoints for the High School Management System API
"""

from datetime import datetime, timedelta, timezone
import secrets

from fastapi import APIRouter, Cookie, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel
from typing import Dict, Any

from ..database import sessions_collection, teachers_collection, verify_password

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


class LoginRequest(BaseModel):
    username: str
    password: str


def require_session(session: str | None = Cookie(default=None)) -> Dict[str, Any]:
    if not session:
        raise HTTPException(status_code=401, detail="Authentication required")
    saved = sessions_collection.find_one({
        "_id": session,
        "expires_at": {"$gt": datetime.now(timezone.utc)},
    })
    teacher = teachers_collection.find_one({"_id": saved["username"]}) if saved else None
    if not teacher:
        raise HTTPException(status_code=401, detail="Authentication required")
    return {
        "username": teacher["username"],
        "display_name": teacher["display_name"],
        "role": teacher["role"],
    }


def require_mutation_session(
    user: Dict[str, Any] = Depends(require_session),
    x_requested_with: str | None = Header(default=None),
) -> Dict[str, Any]:
    if x_requested_with != "XMLHttpRequest":
        raise HTTPException(status_code=403, detail="Invalid request")
    return user


@router.post("/login")
def login(credentials: LoginRequest, request: Request, response: Response) -> Dict[str, Any]:
    """Login a teacher account"""
    # Find the teacher in the database
    teacher = teachers_collection.find_one({"_id": credentials.username})

    # Verify password using Argon2 verifier from database.py
    if not teacher or not verify_password(teacher.get("password", ""), credentials.password):
        raise HTTPException(
            status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    sessions_collection.insert_one({
        "_id": token,
        "username": teacher["username"],
        "expires_at": datetime.now(timezone.utc) + timedelta(hours=12),
    })
    response.set_cookie(
        "session", token, max_age=12 * 60 * 60, httponly=True,
        secure=request.url.scheme == "https", samesite="strict",
    )
    return {
        "username": teacher["username"],
        "display_name": teacher["display_name"],
        "role": teacher["role"]
    }


@router.get("/check-session")
def check_session(user: Dict[str, Any] = Depends(require_session)) -> Dict[str, Any]:
    """Return the user associated with the current session."""
    return user


@router.post("/logout")
def logout(
    response: Response,
    session: str | None = Cookie(default=None),
    user: Dict[str, Any] = Depends(require_mutation_session),
) -> Dict[str, str]:
    sessions_collection.delete_one({"_id": session})
    response.delete_cookie("session")
    return {"message": "Logged out"}
