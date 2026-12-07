import math
import requests
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MinMaxScaler
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from firebase_admin import firestore
from datetime import datetime
from zoneinfo import ZoneInfo

router = APIRouter()

def get_db():
    return firestore.client()

class OperatingHours(BaseModel):
    open: str
    close: str

class AddFacilityRequest(BaseModel):
    name:       str
    address:    str
    contact:    str
    barangay:   str
    open_time:  str
    close_time: str
    latitude:   float
    longitude:  float
    sport_type: list
    is_active:  bool

class EditFacilityRequest(BaseModel):
    name:       str
    address:    str
    contact:    str
    barangay:   str
    open_time:  str
    close_time: str
    latitude:   float
    longitude:  float
    sport_type: list
    is_active:  bool

class RecommendRequest(BaseModel):
    preferred_sport: str
    preferred_time:  str  
    user_lat:        float
    user_lng:        float
    max_distance:    float


# GET ALL FACILITIES ENDPOINT
@router.get("/facilities")
def get_facilities():
    db = get_db()
    docs = db.collection("facility").where(filter=firestore.FieldFilter("is_active", "==", True)).stream()
    
    facilities = []
    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id   
        facilities.append(data)
        
    return {"success": True, "facilities": facilities, "total": len(facilities)}

# ADD FACILITY ENDPOINT
@router.post("/add-facility")
def add_facility(request: AddFacilityRequest):
    db = get_db()

    # build the facility document
    facility_data = {
        "name":       request.name.strip(),
        "address":    request.address.strip(),
        "contact":    request.contact.strip(),
        "barangay":   request.barangay.strip(),
        "operating_hours": {
            "open":  request.open_time.strip(),
            "close": request.close_time.strip()
        },
        "latitude":   request.latitude,
        "longitude":  request.longitude,
        "sport_type": request.sport_type,
        "is_active":  request.is_active
    }

    # add to firestore — it auto generates the document id
    db.collection("facility").add(facility_data)

    return {"success": True, "message": "Facility added successfully"}


# EDIT FACILITY ENDPOINT
@router.put("/edit-facility/{facility_id}")
def edit_facility(facility_id: str, request: EditFacilityRequest):
    db = get_db()

    # check if facility exists first
    facility_ref = db.collection("facility").document(facility_id)
    facility_doc = facility_ref.get()

    if not facility_doc.exists:
        raise HTTPException(status_code=404, detail="Facility not found")

    # update the fields
    updated_data = {
        "name":       request.name.strip(),
        "address":    request.address.strip(),
        "contact":    request.contact.strip(),
        "barangay":   request.barangay.strip(),
        "operating_hours": {
            "open":  request.open_time.strip(),
            "close": request.close_time.strip()
        },
        "latitude":   request.latitude,
        "longitude":  request.longitude,
        "sport_type": request.sport_type,
        "is_active":  request.is_active
    }

    facility_ref.update(updated_data)

    return {"success": True, "message": "Facility updated successfully"}


# DELETE FACILITY ENDPOINT
@router.delete("/delete-facility/{facility_id}")
def delete_facility(facility_id: str):
    db = get_db()

    # check if facility exists first
    facility_ref = db.collection("facility").document(facility_id)
    facility_doc = facility_ref.get()

    if not facility_doc.exists:
        raise HTTPException(status_code=404, detail="Facility not found")

    facility_ref.delete()

    return {"success": True, "message": "Facility deleted successfully"}


# FACILITY RECOMMENDER ENDPOINT
@router.post("/recommend-facilities")
def recommend_facilities(request: RecommendRequest):
    db = get_db()

    preferred_sport = request.preferred_sport.strip().lower()
    preferred_time  = request.preferred_time.strip()

    all_facilities = fetch_facilities(db)

    # pass 1: haversine filter with 1.5x buffer
    # we use a looser buffer because haversine measures straight-line distance
    # roads are not straight so real road distance is usually longer
    # the buffer prevents us from excluding facilities that are actually within range by road
    haversine_buffer = request.max_distance * 1.5
    filtered_facilities = rule_based_filtering(
        preferred_sport,
        all_facilities,
        haversine_buffer,
        request.user_lat,
        request.user_lng,
        preferred_time
    )

    if not filtered_facilities:
        raise HTTPException(
            status_code=404,
            detail="No facilities found for '" + preferred_sport + "' thats available at " + preferred_time
        )

    # pass 2: routes api — get real road distance for each filtered facility
    # only keep facilities that are within the user's actual max distance by road
    facilities_with_road_distance = []

    for facility in filtered_facilities:
        facility_lat = facility.get("latitude")
        facility_lng = facility.get("longitude")

        road_distance = get_road_distance(request.user_lat, request.user_lng, facility_lat, facility_lng)

        # if routes api failed for this facility, fall back to haversine distance
        if road_distance is None:
            road_distance = get_distance(facility, request.user_lat, request.user_lng)

        # only keep if within the user's actual max distance by road
        if road_distance <= request.max_distance:
            facility["road_distance"] = road_distance
            facilities_with_road_distance.append(facility)

    if len(facilities_with_road_distance) == 0:
        raise HTTPException(
            status_code=404,
            detail="No facilities found within " + str(request.max_distance) + " km by road."
        )

    # compute scores using real road distance
    facility_scores = []
    for facility in facilities_with_road_distance:
        facility_scores.append({
            "facility":    facility,
            "sport_score": sport_score(facility, preferred_sport),
            "hours_score": hours_score(facility, preferred_time),
            "distance":    facility.get("road_distance"),  # use road distance, not haversine
        })

    top_facilities = weighted_knn(facility_scores)

    return {
        "success":         True,
        "total_matched":   len(facilities_with_road_distance),
        "recommendations": top_facilities,
    }


# calls google routes api and returns real road distance in km
def get_road_distance(user_lat, user_lng, facility_lat, facility_lng):

    # if coordinates are missing, skip this facility
    if facility_lat is None or facility_lng is None:
        return None

    url = "https://routes.googleapis.com/directions/v2:computeRoutes"

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": ROUTES_API_KEY,
        # we only need distance, not the full polyline — saves bandwidth
        "X-Goog-FieldMask": "routes.distanceMeters"
    }

    body = {
        "origin": {
            "location": {
                "latLng": {
                    "latitude": user_lat,
                    "longitude": user_lng
                }
            }
        },
        "destination": {
            "location": {
                "latLng": {
                    "latitude": facility_lat,
                    "longitude": facility_lng
                }
            }
        },
        "travelMode": "WALK",
        "computeAlternativeRoutes": False
    }

    try:
        response = requests.post(url, json=body, headers=headers)

        if response.status_code != 200:
            return None

        data = response.json()

        # if routes key is missing, api returned no results
        if "routes" not in data or len(data["routes"]) == 0:
            return None

        # convert meters to km
        distance_meters = data["routes"][0]["distanceMeters"]
        distance_km = round(distance_meters / 1000, 2)

        return distance_km

    except Exception as e:
        return None


# FIREBASE STUFF
def fetch_facilities(db):
    docs = db.collection("facility").where(filter=firestore.FieldFilter("is_active", "==", True)).stream()
    facilities = []
    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id
        facilities.append(data)
    return facilities


# RULE BASED FILTERING
def rule_based_filtering(preferred_sport, all_facilities, max_distance, user_lat, user_lng, preferred_time):
    filtered_list = []

    for facility in all_facilities:
        sport_types = facility.get("sport_type", [])

        if isinstance(sport_types, str):
            sport_types = sport_types.split(",")

        cleaned_sports = []
        for sport in sport_types:
            cleaned_sports.append(sport.strip().lower())

        if preferred_sport in cleaned_sports:
            dist = get_distance(facility, user_lat, user_lng)
            if dist <= max_distance:
                h_score = hours_score(facility, preferred_time)
                print(facility.get("name"), "- h_score:", h_score)
                if h_score > 0.0:
                    filtered_list.append(facility)

    return filtered_list


def sport_score(facility, preferred_sport):
    sport_types = facility.get("sport_type", [])

    if isinstance(sport_types, str):
        sport_types = sport_types.split(",")

    cleaned_sports = []
    for sport in sport_types:
        cleaned_sports.append(sport.strip().lower())

    if len(cleaned_sports) > 0:
        if cleaned_sports[0] == preferred_sport:
            return 1.0
        elif preferred_sport in cleaned_sports:
            return 0.5
        else:
            return 0.0


def convert_to_24hr(time):
    time = time.strip().upper()

    if "AM" not in time and "PM" not in time:
        return int(time.split(":")[0])

    if "PM" in time:
        time_str = time.replace("PM", "")
        time_str = time_str.strip()
        hour_str = time_str.split(":")[0]
        hour = int(hour_str)
        if hour != 12:
            hour = hour + 12
    else:
        time_str = time.replace("AM", "")
        time_str = time_str.strip()
        hour_str = time_str.split(":")[0]
        hour = int(hour_str)
        if hour == 12:
            hour = 0

    return hour

# gets if its monday, tuesday, or wednesday today
def get_today_key():
    ph_time = datetime.now(ZoneInfo("Asia/Manila"))
    return ph_time.strftime("%A").lower()


def hours_score(facility, preferred_time):
    today_key = get_today_key()
    by_day    = facility.get("operating_hours_by_day")

    time_ranges = []

    # handles if facility has operating_hours_by_day instead of the operating_hours one
    if by_day is not None and isinstance(by_day, dict) and today_key in by_day:
        today_value = by_day[today_key]

        if isinstance(today_value, list):
            # already a list of time ranges 
            time_ranges = today_value
        elif isinstance(today_value, dict):
            # single set of hours for that day — wrap it so the loop below still works
            time_ranges = [today_value]

    # if facility only has operating_hours field
    else:
        operating_hours = facility.get("operating_hours", {})

        if isinstance(operating_hours, dict):
            open_str  = operating_hours.get("open", "").strip()
            close_str = operating_hours.get("close", "").strip()
        else:
            hours_split = operating_hours.split("-")
            open_str  = hours_split[0].strip()
            close_str = hours_split[1].strip()

        if open_str and close_str:
            time_ranges = [{"open": open_str, "close": close_str}]

    if len(time_ranges) == 0:
        return 0.0

    user_hour = convert_to_24hr(preferred_time)

    for time_range in time_ranges:
        open_str  = time_range.get("open", "").strip()
        close_str = time_range.get("close", "").strip()

        if not open_str or not close_str:
            continue

        open_time  = convert_to_24hr(open_str)
        close_time = convert_to_24hr(close_str)

        if close_time < open_time:
            if user_hour >= open_time or user_hour < close_time:
                return 1.0
        else:
            if user_hour >= open_time and user_hour < close_time:
                return 1.0

    return 0.0


def get_distance(facility, user_lat, user_lng):
    facility_lat = facility.get("latitude")
    facility_lng = facility.get("longitude")

    # if coordinates are missing return huge distance so it gets filtered out
    if facility_lat is None or facility_lng is None:
        return 9999.0

    radius   = 6371
    diff_lat = math.radians(facility_lat - user_lat)
    diff_lng = math.radians(facility_lng - user_lng)

    a = math.sin(diff_lat / 2) ** 2 + math.cos(math.radians(user_lat)) * math.cos(math.radians(facility_lat)) * math.sin(diff_lng / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = radius * c
    return round(distance, 2)


def weighted_knn(facility_scores):
    w1 = 0.50
    w2 = 0.30
    w3 = 0.20

    distances = []
    for score in facility_scores:
        distances.append(score["distance"])

    distance_array       = np.array(distances).reshape(-1, 1)
    scaler               = MinMaxScaler()
    normalized_distances = scaler.fit_transform(distance_array)

    score_matrix = []
    for i in range(len(facility_scores)):
        distance  = 1 - normalized_distances[i][0]
        s_score   = facility_scores[i]["sport_score"]
        h_score   = facility_scores[i]["hours_score"]

        weighted_distance = w1 * distance
        weighted_sport    = w2 * s_score
        weighted_hours    = w3 * h_score

        score_matrix.append([weighted_distance, weighted_sport, weighted_hours])

    score_matrix       = np.array(score_matrix)
    reference_facility = np.array([[w1, w2, w3]])

    k   = min(3, len(score_matrix))
    knn = NearestNeighbors(n_neighbors=k, metric="euclidean")
    knn.fit(score_matrix)
    knn_distances, top_matches = knn.kneighbors(reference_facility)

    top_facilities = []
    rank = 1
    for i in top_matches[0]:
        item           = facility_scores[i]
        weighted_score = sum(score_matrix[i])

        top_facilities.append({
            "rank":           rank,
            "facility":       item["facility"],
            "weighted_score": round(float(weighted_score), 4),
            "distance":       item["distance"],
            "sport_score":    item["sport_score"],
            "hours_score":    item["hours_score"],
        })

        rank = rank + 1

    return top_facilities