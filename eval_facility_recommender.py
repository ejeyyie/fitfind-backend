import math
import time
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime
from zoneinfo import ZoneInfo

# facility dataset
FACILITIES = [
    {
        "id": "A",
        "name": "RVAHAI Covered Court",
        "barangay": "Alabang",
        "sport_type": ["basketball", "volleyball"],
        "operating_hours": {"open": "7:00 AM", "close": "9:00 PM"},
        "latitude": 14.42625,
        "longitude": 121.0436
    },
    {
        "id": "B",
        "name": "South Green Heights Village Covered Court",
        "barangay": "Putatan",
        "sport_type": ["basketball", "volleyball", "badminton", "pickleball"],
        "operating_hours": {"open": "7:00 AM", "close": "10:00 PM"},
        "latitude": 14.39123,
        "longitude": 121.02571
    },
    {
        "id": "C",
        "name": "Summiteville Covered Court",
        "barangay": "Putatan",
        "sport_type": ["basketball", "volleyball"],
        "operating_hours": {"open": "1:00 PM", "close": "10:00 PM"},
        "latitude": 14.40337,
        "longitude": 121.04368
    },
    {
        "id": "D",
        "name": "La Guerta Covered Court",
        "barangay": "Tunasan",
        "sport_type": ["volleyball", "basketball"],
        "operating_hours": {"open": "7:00 AM", "close": "9:00 PM"},
        "operating_hours_by_day": {
            "monday":    {"open": "7:00 AM", "close": "9:00 PM"},
            "tuesday":   {"open": "7:00 AM", "close": "9:00 PM"},
            "wednesday": {"open": "7:00 AM", "close": "9:00 PM"},
            "thursday":  {"open": "7:00 AM", "close": "9:00 PM"},
            "friday":    {"open": "7:00 AM", "close": "9:00 PM"},
            "saturday":  {"open": "6:00 AM", "close": "9:00 PM"},
            "sunday":    {"open": "6:00 AM", "close": "9:00 PM"},
        },
        "latitude": 14.3875,
        "longitude": 121.04811
    },
    {
        "id": "E",
        "name": "SNV Tennis Club",
        "barangay": "Tunasan",
        "sport_type": ["tennis", "pickleball", "badminton", "billiards"],
        "operating_hours": {"open": "8:00 AM", "close": "11:00 PM"},
        "latitude": 14.38368,
        "longitude": 121.04817
    },
    {
        "id": "F",
        "name": "CKSM Court",
        "barangay": "Putatan",
        "sport_type": ["basketball", "badminton", "pickleball"],
        "operating_hours": {"open": "6:00 AM", "close": "10:00 PM"},
        "latitude": 14.39704,
        "longitude": 121.04685
    },
    {
        "id": "G",
        "name": "Villa Carolina 2 Covered Cour",
        "barangay": "Tunasan",
        "sport_type": ["basketball", "volleyball", "tennis"],
        "operating_hours": {"open": "8:00 AM", "close": "11:00 PM"},
        "latitude": 14.37676,
        "longitude": 121.05101
    },
    {
        "id": "H",
        "name": "Bulwagan Mutual Homes 1 & 2 Tennis Court",
        "barangay": "Putatan",
        "sport_type": ["Tennis"],
        "operating_hours": {"open": "6:00 AM", "close": "6:00 PM"},
        "latitude": 14.40115,
        "longitude": 121.03274
    },
    {
        "id": "I",
        "name": "Tops Billiard Lounge - Alabang",
        "barangay": "Alabang",
        "sport_type": ["billiards"],
        "operating_hours": {"open": "9:00 AM", "close": "2:00 AM"},
        "operating_hours_by_day": {
            "monday":    {"open": "9:00 AM", "close": "2:00 PM"},
            "tuesday":   {"open": "9:00 AM", "close": "2:00 AM"},
            "wednesday": {"open": "9:00 AM", "close": "2:00 AM"},
            "thursday":  {"open": "9:00 AM", "close": "2:00 AM"},
            "friday":    {"open": "9:00 AM", "close": "5:00 AM"},
            "saturday":  {"open": "9:00 AM", "close": "5:00 AM"},
            "sunday":    {"open": "9:00 AM", "close": "2:00 AM"},
        },
        "latitude": 14.42052,
        "longitude": 121.04373
    },
    {
        "id": "J",
        "name": "Filinvest Socialize Housing Covered Court",
        "barangay": "Alabang",
        "sport_type": ["basketball", "volleyball", "badminton"],
        "operating_hours": {"open": "6:00 AM", "close": "10:00 PM"},
        "latitude": 14.42765,
        "longitude": 121.04042
    }
]

# pseudo-user query dataset
SCENARIOS = [

    # 5 set of bball pseudo-user query
    {
        "query": {
            "preferred_sport": "basketball",
            "preferred_time":  "7:00 AM",
            "user_lat":        14.419608,
            "user_lng":        121.043777,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["A", "J"],
    },
    {
        "query": {
            "preferred_sport": "basketball",
            "preferred_time":  "10:00 AM",
            "user_lat":        14.402130,
            "user_lng":        121.046993,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["B", "F"],
    },
    {
        "query": {
            "preferred_sport": "basketball",
            "preferred_time":  "1:00 PM",
            "user_lat":        14.388868,
            "user_lng":        121.043873,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["F", "G"],
    },
    {
        "query": {
            "preferred_sport": "basketball",
            "preferred_time":  "4:00 PM",
            "user_lat":        14.372428,
            "user_lng":        121.031819,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["B", "D"],
    },
    {
        "query": {
            "preferred_sport": "basketball",
            "preferred_time":  "8:00 PM",
            "user_lat":        14.390952,
            "user_lng":        121.025714,
            "max_distance":    1.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["B", "C"],
    },

    # 5 set of volleyball pseudo-user query
    {
        "query": {
            "preferred_sport": "volleyball",
            "preferred_time":  "7:00 AM",
            "user_lat":        14.419608,
            "user_lng":        121.043777,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["A", "J"],
    },
    {
        "query": {
            "preferred_sport": "volleyball",
            "preferred_time":  "10:00 AM",
            "user_lat":        14.402130,
            "user_lng":        121.046993,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["A", "B"],
    },
    {
        "query": {
            "preferred_sport": "volleyball",
            "preferred_time":  "1:00 PM",
            "user_lat":        14.388868,
            "user_lng":        121.043873,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["D", "G"],
    },
    {
        "query": {
            "preferred_sport": "volleyball",
            "preferred_time":  "4:00 PM",
            "user_lat":        14.372428,
            "user_lng":        121.031819,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["D", "G"],
    },
    {
        "query": {
            "preferred_sport": "volleyball",
            "preferred_time":  "8:00 PM",
            "user_lat":        14.390952,
            "user_lng":        121.025714,
            "max_distance":    1.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["D", "G"],
    },

    # 5 set of badminton pseudo-user query
    {
        "query": {
            "preferred_sport": "badminton",
            "preferred_time":  "7:00 AM",
            "user_lat":        14.419608,
            "user_lng":        121.043777,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["J", "E"],
    },
    {
        "query": {
            "preferred_sport": "badminton",
            "preferred_time":  "10:00 AM",
            "user_lat":        14.402130,
            "user_lng":        121.046993,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["F", "E"],
    },
    {
        "query": {
            "preferred_sport": "badminton",
            "preferred_time":  "1:00 PM",
            "user_lat":        14.388868,
            "user_lng":        121.043873,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["D", "E"],
    },
    {
        "query": {
            "preferred_sport": "badminton",
            "preferred_time":  "4:00 PM",
            "user_lat":        14.372428,
            "user_lng":        121.031819,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["B", "F"],
    },
    {
        "query": {
            "preferred_sport": "badminton",
            "preferred_time":  "8:00 PM",
            "user_lat":        14.390952,
            "user_lng":        121.025714,
            "max_distance":    1.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["B", "D"],
    },

    # 5 set of tennis pseudo-user query
    {
        "query": {
            "preferred_sport": "tennis",
            "preferred_time":  "7:00 AM",
            "user_lat":        14.419608,
            "user_lng":        121.043777,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["H"],
    },
    {
        "query": {
            "preferred_sport": "tennis",
            "preferred_time":  "10:00 AM",
            "user_lat":        14.402130,
            "user_lng":        121.046993,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["H", "E"],
    },
    {
        "query": {
            "preferred_sport": "tennis",
            "preferred_time":  "1:00 PM",
            "user_lat":        14.388868,
            "user_lng":        121.043873,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["E", "G"],
    },
    {
        "query": {
            "preferred_sport": "tennis",
            "preferred_time":  "4:00 PM",
            "user_lat":        14.372428,
            "user_lng":        121.031819,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["E", "G"],
    },
    {
        "query": {
            "preferred_sport": "tennis",
            "preferred_time":  "8:00 PM",
            "user_lat":        14.390952,
            "user_lng":        121.025714,
            "max_distance":    1.0,
        },
        "today_key":  "wednesday",
        "answer_key": [""],
    },

    # 5 set of billiards pseudo-user query
    {
        "query": {
            "preferred_sport": "billiards",
            "preferred_time":  "7:00 AM",
            "user_lat":        14.419608,
            "user_lng":        121.043777,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": [""],
    },
    {
        "query": {
            "preferred_sport": "billiards",
            "preferred_time":  "10:00 AM",
            "user_lat":        14.402130,
            "user_lng":        121.046993,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["I"],
    },
    {
        "query": {
            "preferred_sport": "billiards",
            "preferred_time":  "1:00 PM",
            "user_lat":        14.388868,
            "user_lng":        121.043873,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["E", "I"],
    },
    {
        "query": {
            "preferred_sport": "billiards",
            "preferred_time":  "4:00 PM",
            "user_lat":        14.372428,
            "user_lng":        121.031819,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["E", "I"],
    },
    {
        "query": {
            "preferred_sport": "billiards",
            "preferred_time":  "8:00 PM",
            "user_lat":        14.390952,
            "user_lng":        121.025714,
            "max_distance":    1.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["E"],
    },

    # 5 set of pickleball pseudo-user query
    {
        "query": {
            "preferred_sport": "pickleball",
            "preferred_time":  "7:00 AM",
            "user_lat":        14.419608,
            "user_lng":        121.043777,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["F"],
    },
    {
        "query": {
            "preferred_sport": "pickleball",
            "preferred_time":  "10:00 AM",
            "user_lat":        14.402130,
            "user_lng":        121.046993,
            "max_distance":    5.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["E", "F"],
    },
    {
        "query": {
            "preferred_sport": "pickleball",
            "preferred_time":  "1:00 PM",
            "user_lat":        14.388868,
            "user_lng":        121.043873,
            "max_distance":    10.0,
        },
        "today_key":  "wednesday",
        "answer_key": ["E", "F"],
    },
    {   "query": {
            "preferred_sport": "billiards", 
            "preferred_time": "4:00 PM", 
            "user_lat": 14.372428, 
            "user_lng": 121.031819, 
            "max_distance": 10.0
        }, 
        "today_key": "monday", 
        "answer_key": ["E"]
    },
    {   "query": {
            "preferred_sport": "volleyball", 
            "preferred_time": "6:30 AM", 
            "user_lat": 14.372428, 
            "user_lng": 121.031819, 
            "max_distance": 10.0
        }, 
      "today_key": "saturday", 
      "answer_key": ["D", "J"]
    }
]

def get_distance(facility, user_lat, user_lng):
    facility_lat = facility.get("latitude")
    facility_lng = facility.get("longitude")

    if facility_lat is None or facility_lng is None:
        return 9999.0

    radius   = 6371
    diff_lat = math.radians(facility_lat - user_lat)
    diff_lng = math.radians(facility_lng - user_lng)

    a = math.sin(diff_lat / 2) ** 2 + math.cos(math.radians(user_lat)) * math.cos(math.radians(facility_lat)) * math.sin(diff_lng / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(radius * c, 2)


def convert_to_24hr(time_str):
    time_str = time_str.strip().upper()

    if "AM" not in time_str and "PM" not in time_str:
        return int(time_str.split(":")[0])

    if "PM" in time_str:
        cleaned = time_str.replace("PM", "").strip()
        hour    = int(cleaned.split(":")[0])
        if hour != 12:
            hour = hour + 12
    else:
        cleaned = time_str.replace("AM", "").strip()
        hour    = int(cleaned.split(":")[0])
        if hour == 12:
            hour = 0

    return hour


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
    return 0.0


def get_today_key():
    # used only when today_key is not explicitly passed in
    ph_time = datetime.now(ZoneInfo("Asia/Manila"))
    return ph_time.strftime("%A").lower()


def hours_score(facility, preferred_time, today_key=None):
    if today_key is None:
        today_key = get_today_key()

    by_day = facility.get("operating_hours_by_day")

    time_ranges = []

    if by_day is not None and isinstance(by_day, dict) and today_key in by_day:
        today_value = by_day[today_key]

        if isinstance(today_value, list):
            time_ranges = today_value
        elif isinstance(today_value, dict):
            time_ranges = [today_value]
    else:
        operating_hours = facility.get("operating_hours", {})

        if isinstance(operating_hours, dict):
            open_str  = operating_hours.get("open", "").strip()
            close_str = operating_hours.get("close", "").strip()
        else:
            hours_split = operating_hours.split("-")
            open_str    = hours_split[0].strip()
            close_str   = hours_split[1].strip()

        if open_str and close_str:
            time_ranges = [{"open": open_str, "close": close_str}]

    if len(time_ranges) == 0:
        return 0.0

    user_hour = convert_to_24hr(preferred_time)

    for time_range in time_ranges:
        if not isinstance(time_range, dict):
            continue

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


# ze weighted knn
def weighted_knn(facility_scores):
    w1 = 0.50
    w2 = 0.30
    w3 = 0.20

    distances      = [s["distance"] for s in facility_scores]
    distance_array = np.array(distances).reshape(-1, 1)
    scaler         = MinMaxScaler()
    normalized_distances = scaler.fit_transform(distance_array)

    score_matrix = []
    for i in range(len(facility_scores)):
        distance = 1 - normalized_distances[i][0]
        s_score  = facility_scores[i]["sport_score"]
        h_score  = facility_scores[i]["hours_score"]
        score_matrix.append([
            w1 * distance,
            w2 * s_score,
            w3 * h_score
            ])

    score_matrix       = np.array(score_matrix)
    reference_facility = np.array([[w1, w2, w3]])

    k   = min(3, len(score_matrix))
    knn = NearestNeighbors(n_neighbors=k, metric="euclidean")
    knn.fit(score_matrix)
    _, top_matches = knn.kneighbors(reference_facility)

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


# rule-based filter
def rule_based_filtering(preferred_sport, all_facilities, max_distance, user_lat, user_lng, preferred_time, today_key=None):
    filtered_list = []

    for facility in all_facilities:
        sport_types = facility.get("sport_type", [])

        if isinstance(sport_types, str):
            sport_types = sport_types.split(",")

        cleaned_sports = []
        for sport in sport_types:
            cleaned_sports.append(sport.strip().lower())

        if preferred_sport in cleaned_sports:
            dist    = get_distance(facility, user_lat, user_lng)
            h_score = hours_score(facility, preferred_time, today_key)
            if dist <= max_distance and h_score > 0.0:
                filtered_list.append(facility)

    return filtered_list


# run rule-based filter + weighted knn
def run_hybrid(query, today_key=None):
    preferred_sport  = query["preferred_sport"].strip().lower()
    preferred_time   = query["preferred_time"].strip()
    user_lat         = query["user_lat"]
    user_lng         = query["user_lng"]
    max_distance     = query["max_distance"]
    haversine_buffer = max_distance * 1.5

    filtered = rule_based_filtering(preferred_sport, FACILITIES, haversine_buffer, user_lat, user_lng, preferred_time, today_key)

    if not filtered:
        return []

    facility_scores = []
    for facility in filtered:
        facility_scores.append({
            "facility":    facility,
            "sport_score": sport_score(facility, preferred_sport),
            "hours_score": hours_score(facility, preferred_time, today_key),
            "distance":    get_distance(facility, user_lat, user_lng),
        })

    return weighted_knn(facility_scores)


# runs vanilla weighted knn
def run_vanilla(query, today_key=None):
    preferred_sport = query["preferred_sport"].strip().lower()
    preferred_time  = query["preferred_time"].strip()
    user_lat        = query["user_lat"]
    user_lng        = query["user_lng"]

    facility_scores = []
    for facility in FACILITIES:
        facility_scores.append({
            "facility":    facility,
            "sport_score": sport_score(facility, preferred_sport),
            "hours_score": hours_score(facility, preferred_time, today_key),
            "distance":    get_distance(facility, user_lat, user_lng),
        })

    if not facility_scores:
        return []

    return weighted_knn(facility_scores)


# gets the average response time of a single query
def measure_response_time(run_func, query, today_key, runs=5):
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        run_func(query, today_key)
        end   = time.perf_counter()
        times.append((end - start) * 1000)
    return round(sum(times) / len(times), 2)


# runs both algo and outputs results
def run_evaluation():

    for i in range(len(SCENARIOS)):
        scenario   = SCENARIOS[i]
        query      = scenario["query"]
        today_key  = scenario["today_key"]
        answer_key = scenario["answer_key"]

        print("\n" + "-" * 70)
        print("SCENARIO " + str(i + 1))
        print("Sport: " + query["preferred_sport"])
        print("Time: " + query["preferred_time"])
        print("Day: " + today_key)
        print("Max Distance: " + str(query["max_distance"]) + " km")
        print("Answer Key: " + str(answer_key))

        # hybrid algo section
        hybrid_results = run_hybrid(query, today_key)
        hybrid_time    = measure_response_time(run_hybrid, query, today_key)

        print("\nHYBRID ALGO: ")
        print("Avg Response Time: " + str(hybrid_time) + " ms")

        if not hybrid_results:
            print("  [HYBRID] No results returned.")
        else:
            for result in hybrid_results:
                fac = result["facility"]
                print("Rank" + str(result["rank"]) + ": " + fac["id"] + " - " + fac["name"] + " | Score: " + str(result["weighted_score"]) + " | Distance: " + str(result["distance"]) + " km")

        # vanilla algo section
        vanilla_results = run_vanilla(query, today_key)
        vanilla_time    = measure_response_time(run_vanilla, query, today_key)

        print("\nVANILLA ALGO: ")
        print("Avg Response Time: " + str(vanilla_time) + " ms")

        if not vanilla_results:
            print("VANILLA ALGO -  No results returned.")
        else:
            for result in vanilla_results:
                fac = result["facility"]
                print("Rank " + str(result["rank"]) + ": " + fac["id"] + " - " + fac["name"] + " | Score: " + str(result["weighted_score"]) + " | Distance: " + str(result["distance"]) + " km")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    run_evaluation()