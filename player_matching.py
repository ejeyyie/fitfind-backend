from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta, timezone
import firebase_admin
from firebase_admin import firestore

# ── ROUTER ────────────────────────────────────────────────────────────────────
router = APIRouter()
#hello man
# ── DB ────────────────────────────────────────────────────────────────────────
# Reuses the Firebase app already initialized in main.py
def get_db():
    return firestore.client()

# ── CONFIG ────────────────────────────────────────────────────────────────────
WEIGHTS = {
    "game_type":    35,
    "skill_level":  35,
    "game_mode":    15,
    "time":         10,
    "age_range":     5,
}

SKILL_LEVELS = ["beginner", "intermediate", "advanced"]

SPORT_MODES = {
    "basketball": ["1v1", "2v2", "3v3", "5v5"],
    "tennis":     ["Singles", "Doubles"],
    "badminton":  ["Singles", "Doubles"],
    "volleyball": ["3v3", "6v6"],
}

LOBBY_EXPIRY_MINUTES = 10

# ── MODELS ────────────────────────────────────────────────────────────────────
class CreateLobbyRequest(BaseModel):
    user_id:   str
    game_mode: str
    game_type: str
    time:      str
    location:  str

class FindLobbyRequest(BaseModel):
    user_id:    str
    sport_type: str
    game_mode:  Optional[str] = None
    game_type:  str
    time:       str
    location:   str

# ── HELPERS ───────────────────────────────────────────────────────────────────
def skill_distance(user_skill: str, lobby_skill: str) -> int:
    try:
        u = SKILL_LEVELS.index(user_skill.lower())
        l = SKILL_LEVELS.index(lobby_skill.lower())
        return abs(u - l)
    except ValueError:
        return 2

def score_lobby(user: dict, lobby: dict) -> tuple:
    score = 0
    notes = []

    user_mode = user.get("game_mode")
    if user_mode:
        lobby_mode = lobby.get("GAME MODE", "")
        if lobby_mode.lower() == user_mode.lower():
            score += WEIGHTS["game_mode"]
            notes.append(f"✅ Game mode matches ({lobby_mode})")
        elif lobby_mode == "":
            notes.append("⚠️ Game mode not specified in lobby")
        else:
            notes.append(f"❌ Game mode: {lobby_mode} vs your {user_mode}")

    if lobby.get("GAME TYPE", "").lower() == user["game_type"].lower():
        score += WEIGHTS["game_type"]
        notes.append("✅ Game type matches")
    else:
        notes.append(f"❌ Game type: {lobby.get('GAME TYPE','?')} vs your {user['game_type']}")

    dist = skill_distance(user["skill_level"], lobby.get("SKILL LEVEL", ""))
    if dist == 0:
        score += WEIGHTS["skill_level"]
        notes.append("✅ Skill level matches exactly")
    elif dist == 1:
        score += WEIGHTS["skill_level"] // 2
        notes.append(f"⚠️ Skill level nearby ({lobby.get('SKILL LEVEL','?')})")
    else:
        notes.append(f"❌ Skill level too far ({lobby.get('SKILL LEVEL','?')})")

    lobby_time = lobby.get("TIME", "").lower()
    user_time  = user["time"].lower()
    if lobby_time == "anytime" or user_time == "anytime":
        score += WEIGHTS["time"]
        notes.append("✅ Time is flexible")
    elif lobby_time == user_time:
        score += WEIGHTS["time"]
        notes.append("✅ Time matches")
    else:
        notes.append(f"⚠️ Time differs ({lobby.get('TIME','?')})")

    try:
        lobby_age = int(lobby.get("AGE", 0))
        age_diff  = abs(user["age"] - lobby_age)
        if age_diff <= 5:
            score += WEIGHTS["age_range"]
            notes.append(f"✅ Close age (lobby host is {lobby_age})")
        elif age_diff <= 10:
            score += WEIGHTS["age_range"] // 2
            notes.append(f"⚠️ Moderate age gap ({lobby_age})")
        else:
            notes.append(f"❌ Large age gap (lobby host is {lobby_age})")
    except ValueError:
        pass

    return score, notes

def delete_expired_lobbies():
    db = get_db()
    now = datetime.now(timezone.utc)
    docs = db.collection("lobbies").stream()
    deleted = 0
    for doc in docs:
        data = doc.to_dict()
        expires_at = data.get("EXPIRES_AT")
        if expires_at and expires_at < now:
            db.collection("lobbies").document(doc.id).delete()
            deleted += 1
    return deleted

# ── CREATE LOBBY ──────────────────────────────────────────────────────────────
@router.post("/create-lobby")
def create_lobby(request: CreateLobbyRequest):
    db = get_db()
    try:
        user_doc = db.collection("users").document(request.user_id).get()
        if not user_doc.exists:
            raise HTTPException(status_code=404, detail="User not found!")

        profile = user_doc.to_dict()

        lobby_ref = db.collection("lobbies").document()

        expires_at = datetime.now(timezone.utc) + timedelta(minutes=LOBBY_EXPIRY_MINUTES)

        lobby_data = {
            "LOBBY_NAME":  f"{profile['name']}'s lobby", #test
            "NAME":        profile["name"],
            "AGE":         profile["age"],
            "GENDER":      profile["gender"],
            "SKILL LEVEL": profile["skill_level"],
            "SPORT TYPE":  profile["sport_type"],
            "GAME MODE":   request.game_mode,
            "GAME TYPE":   request.game_type,
            "TIME":        request.time,
            "LOCATION":    request.location,
            "EXPIRES_AT":  expires_at,
            "STATUS":      "active",
            "CREATED_BY":  request.user_id,
        }

        lobby_ref.set(lobby_data)

        return {
            "success":    True,
            "lobby_id":   lobby_ref.id,
            "lobby_name": f"{profile['name']}'s Lobby",
            "expires_at": expires_at.isoformat(),
            "message":    f"{profile['name']} created successfully!",
            "lobby":      lobby_data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── FIND LOBBIES ──────────────────────────────────────────────────────────────
@router.post("/find-lobbies")
def find_lobbies(request: FindLobbyRequest):
    db = get_db()
    try:
        deleted = delete_expired_lobbies()

        user_doc = db.collection("users").document(request.user_id).get()
        if not user_doc.exists:
            raise HTTPException(status_code=404, detail="User not found!")

        profile = user_doc.to_dict()

        user = {
            "name":        profile["name"],
            "age":         profile["age"],
            "skill_level": profile["skill_level"],
            "sport_type":  request.sport_type,
            "game_mode":   request.game_mode,
            "game_type":   request.game_type,
            "time":        request.time,
            "location":    request.location,
        }

        docs = db.collection("lobbies").stream()
        all_lobbies = []
        for doc in docs:
            data  = doc.to_dict()
            lobby = {k.upper(): str(v) for k, v in data.items()}
            lobby["_id"] = doc.id
            all_lobbies.append(lobby)

        if not all_lobbies:
            return {"success": True, "matches": [], "message": "No lobbies available"}

        filtered = [lb for lb in all_lobbies
                    if lb.get("SPORT TYPE", "").lower() == request.sport_type.lower()]

        if not filtered:
            return {
                "success": True,
                "matches": [],
                "message": f"No lobbies found for {request.sport_type}"
            }

        max_possible = sum(WEIGHTS.values())
        results = []
        for lobby in filtered:
            sc, notes = score_lobby(user, lobby)
            results.append({
                "lobby_id":   lobby["_id"],
                "lobby_name": lobby.get("LOBBY_NAME", f"{lobby.get('NAME', '?')}'s Lobby"),
                "name":       lobby.get("NAME", "?"),
                "sport":      lobby.get("SPORT TYPE", "?"),
                "game_mode":  lobby.get("GAME MODE", "N/A"),
                "game_type":  lobby.get("GAME TYPE", "?"),
                "skill":      lobby.get("SKILL LEVEL", "?"),
                "time":       lobby.get("TIME", "?"),
                "location":   lobby.get("LOCATION", "?"),
                "score":      sc,
                "percentage": f"{sc/max_possible*100:.0f}%",
                "notes":      notes,
            })

        results.sort(key=lambda x: x["score"], reverse=True)

        return {
            "success":         True,
            "total_matches":   len(results),
            "expired_removed": deleted,
            "best_match":      results[0] if results else None,
            "all_matches":     results,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── GET ALL LOBBIES ───────────────────────────────────────────────────────────
@router.get("/lobbies")
def get_all_lobbies():
    db = get_db()
    try:
        delete_expired_lobbies()
        docs    = db.collection("lobbies").stream()
        lobbies = []
        for doc in docs:
            data = doc.to_dict()
            data["_id"] = doc.id
            lobbies.append(data)
        return {
            "success": True,
            "total":   len(lobbies),
            "lobbies": lobbies
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── DELETE EXPIRED ────────────────────────────────────────────────────────────
@router.delete("/delete-expired")
def trigger_delete_expired():
    try:
        deleted = delete_expired_lobbies()
        return {
            "success": True,
            "deleted": deleted,
            "message": f"Removed {deleted} expired lobby/lobbies."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
