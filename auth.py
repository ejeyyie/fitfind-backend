from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from firebase_admin import firestore
from datetime import datetime, timezone
import hashlib
import uuid

router = APIRouter()

def get_db():
    return firestore.client()

# ── MODELS ────────────────────────────────────────────────────────────────────
class RegisterRequest(BaseModel):
    username:    str
    password:    str
    name:        str
    age:         int
    gender:      str
    skill_level: str   # comes directly from quiz result: Beginner / Intermediate / Advanced
    sport_type:  str

class LoginRequest(BaseModel):
    username: str
    password: str

# ── HELPERS ───────────────────────────────────────────────────────────────────
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# ── REGISTER ──────────────────────────────────────────────────────────────────
@router.post("/register")
def register(request: RegisterRequest):
    db = get_db()
    try:
        # Check if username already taken
        existing = db.collection("users") \
                     .where("username", "==", request.username) \
                     .limit(1).stream()

        if any(True for _ in existing):
            raise HTTPException(status_code=400, detail="Username already taken!")

        # Validate skill level
        valid_skills = ["Beginner", "Intermediate", "Advanced"]
        if request.skill_level not in valid_skills:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid skill level. Must be one of: {', '.join(valid_skills)}"
            )

        # Validate sport
        valid_sports = ["Basketball", "Badminton", "Volleyball", "Tennis"]
        if request.sport_type not in valid_sports:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid sport. Must be one of: {', '.join(valid_sports)}"
            )

        user_id = str(uuid.uuid4())

        user_data = {
            "user_id":     user_id,
            "username":    request.username,
            "password":    hash_password(request.password),
            "name":        request.name,
            "age":         request.age,
            "gender":      request.gender,
            "skill_level": request.skill_level,   # saved directly from quiz
            "sport_type":  request.sport_type,
            "created_at":  datetime.now(timezone.utc),
        }

        db.collection("users").document(user_id).set(user_data)

        return {
            "success": True,
            "user_id": user_id,
            "message": f"Account created successfully!",
            "profile": {
                "name":        request.name,
                "age":         request.age,
                "gender":      request.gender,
                "skill_level": request.skill_level,
                "sport_type":  request.sport_type,
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── LOGIN ─────────────────────────────────────────────────────────────────────
@router.post("/login")
def login(request: LoginRequest):
    db = get_db()
    try:
        users = db.collection("users") \
                  .where("username", "==", request.username) \
                  .limit(1).stream()

        user_doc = next((doc for doc in users), None)

        if not user_doc:
            raise HTTPException(status_code=401, detail="Username not found!")

        user = user_doc.to_dict()

        if user["password"] != hash_password(request.password):
            raise HTTPException(status_code=401, detail="Incorrect password!")

        return {
            "success":  True,
            "user_id":  user["user_id"],
            "is_admin": user.get("is_admin", False),  # ← add this
            "message":  f"Welcome back, {user['name']}!",
            "profile": {
                "name":        user["name"],
                "age":         user["age"],
                "gender":      user["gender"],
                "skill_level": user["skill_level"],
                "sport_type":  user["sport_type"],
    }
}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── GET PROFILE ───────────────────────────────────────────────────────────────
@router.get("/profile/{user_id}")
def get_profile(user_id: str):
    db = get_db()
    try:
        doc = db.collection("users").document(user_id).get()

        if not doc.exists:
            raise HTTPException(status_code=404, detail="User not found!")

        user = doc.to_dict()
        user.pop("password", None)  # never return password

        return {
            "success": True,
            "profile": user
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))