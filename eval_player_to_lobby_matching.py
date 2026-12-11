import math

LOBBIES = [
    {
        "lobby_id":       "A",
        "lobby_name":     "Lobby A",
        "sport_type":     "basketball",
        "game_mode":      "3v3",
        "game_format":    "friendly",
        "scheduled_time": "9:00 AM",
        "skill_level":    "beginner",
        "facility_name":  "Summiteville Covered Court",
        "facility_lat":   14.40337,
        "facility_lng":   121.04368,
    },
    {
        "lobby_id":       "B",
        "lobby_name":     "Lobby B",
        "sport_type":     "basketball",
        "game_mode":      "5v5",
        "game_format":    "competitive",
        "scheduled_time": "3:00 PM",
        "skill_level":    "advanced",
        "facility_name":  "La Guerta Covered Court",
        "facility_lat":   14.38753,
        "facility_lng":   121.04811,
    },
    {
        "lobby_id":       "C",
        "lobby_name":     "Lobby C",
        "sport_type":     "volleyball",
        "game_mode":      "2v2",
        "game_format":    "practice",
        "scheduled_time": "9:00 AM",
        "skill_level":    "beginner",
        "facility_name":  "Summiteville Covered Court",
        "facility_lat":   14.40337,
        "facility_lng":   121.04368,
    },
    {
        "lobby_id":       "D",
        "lobby_name":     "Lobby D",
        "sport_type":     "volleyball",
        "game_mode":      "6v6",
        "game_format":    "competitive",
        "scheduled_time": "3:00 PM",
        "skill_level":    "advanced",
        "facility_name":  "La Guerta Covered Court",
        "facility_lat":   14.38753,
        "facility_lng":   121.04811,
    },
    {
        "lobby_id":       "E",
        "lobby_name":     "Lobby E",
        "sport_type":     "badminton",
        "game_mode":      "singles",
        "game_format":    "friendly",
        "scheduled_time": "9:00 AM",
        "skill_level":    "beginner",
        "facility_name":  "CKSM Court",
        "facility_lat":   14.39704,
        "facility_lng":   121.04685,
    },
    {
        "lobby_id":       "F",
        "lobby_name":     "Lobby F",
        "sport_type":     "badminton",
        "game_mode":      "doubles",
        "game_format":    "practice",
        "scheduled_time": "3:00 PM",
        "skill_level":    "intermediate",
        "facility_name":  "SNV Tennis Club",
        "facility_lat":   14.38368,
        "facility_lng":   121.04817,
    },
    {
        "lobby_id":       "G",
        "lobby_name":     "Lobby G",
        "sport_type":     "tennis",
        "game_mode":      "singles",
        "game_format":    "practice",
        "scheduled_time": "9:00 AM",
        "skill_level":    "intermediate",
        "facility_name":  "SNV Tennis Club",
        "facility_lat":   14.38368,
        "facility_lng":   121.04817,
    },
    {
        "lobby_id":       "H",
        "lobby_name":     "Lobby H",
        "sport_type":     "tennis",
        "game_mode":      "doubles",
        "game_format":    "friendly",
        "scheduled_time": "3:00 PM",
        "skill_level":    "beginner",
        "facility_name":  "SNV Tennis Club",
        "facility_lat":   14.38368,
        "facility_lng":   121.04817,
    },
    {
        "lobby_id":       "I",
        "lobby_name":     "Lobby I",
        "sport_type":     "pickleball",
        "game_mode":      "singles",
        "game_format":    "friendly",
        "scheduled_time": "9:00 AM",
        "skill_level":    "beginner",
        "facility_name":  "CKSM Court",
        "facility_lat":   14.39704,
        "facility_lng":   121.04685,
    },
    {
        "lobby_id":       "J",
        "lobby_name":     "Lobby J",
        "sport_type":     "pickleball",
        "game_mode":      "doubles",
        "game_format":    "competitive",
        "scheduled_time": "3:00 PM",
        "skill_level":    "advanced",
        "facility_name":  "South Green Heights Village Covered Court",
        "facility_lat":   14.39123,
        "facility_lng":   121.02571,
    },
    {
        "lobby_id":       "K",
        "lobby_name":     "Lobby K",
        "sport_type":     "billiards",
        "game_mode":      "8-ball",
        "game_format":    "practice",
        "scheduled_time": "9:00 AM",
        "skill_level":    "intermediate",
        "facility_name":  "SNV Tennis Club",
        "facility_lat":   14.38368,
        "facility_lng":   121.04817,
    },
    {
        "lobby_id":       "L",
        "lobby_name":     "Lobby L",
        "sport_type":     "billiards",
        "game_mode":      "9-ball",
        "game_format":    "friendly",
        "scheduled_time": "3:00 PM",
        "skill_level":    "intermediate",
        "facility_name":  "Tops Billiard Lounge - Alabang",
        "facility_lat":   14.42052,
        "facility_lng":   121.04373,
    },

    # NEW — competing lobbies, added so skill-level tiering has real candidates to differentiate
    {
        "lobby_id":       "M",
        "lobby_name":     "Lobby M",
        "sport_type":     "basketball",
        "game_mode":      "3v3",
        "game_format":    "competitive",
        "scheduled_time": "11:00 AM",
        "skill_level":    "advanced",
        "facility_name":  "Villa Carolina 2 Covered Court",
        "facility_lat":   14.37676,
        "facility_lng":   121.05101,
    },
    {
        "lobby_id":       "N",
        "lobby_name":     "Lobby N",
        "sport_type":     "badminton",
        "game_mode":      "singles",
        "game_format":    "competitive",
        "scheduled_time": "5:00 PM",
        "skill_level":    "advanced",
        "facility_name":  "South Green Heights Village Covered Court",
        "facility_lat":   14.39123,
        "facility_lng":   121.02571,
    },
    {
        "lobby_id":       "O",
        "lobby_name":     "Lobby O",
        "sport_type":     "pickleball",
        "game_mode":      "singles",
        "game_format":    "practice",
        "scheduled_time": "5:00 PM",
        "skill_level":    "intermediate",
        "facility_name":  "Villa Carolina 2 Covered Court",
        "facility_lat":   14.37676,
        "facility_lng":   121.05101,
    },
]

SCENARIOS = [
    {
        "query": {
            "sport_type":     "basketball",
            "game_mode":      "3v3",
            "game_format":    "friendly",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.419608,
            "user_lng":       121.043777,
        },
        "answer_key": "A",
    },
    {
        "query": {
            "sport_type":     "basketball",
            "game_mode":      "3v3",
            "game_format":    "friendly",
            "scheduled_time": "5:00 PM",
            "skill_level":    "advanced",
            "user_lat":       14.402130,
            "user_lng":       121.046993,
        },
        "answer_key": "M",
    },
    {
        "query": {
            "sport_type":     "basketball",
            "game_mode":      "3v3",
            "game_format":    "competitive",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.388868,
            "user_lng":       121.043873,
        },
        "answer_key": "A",
    },
    {
        "query": {
            "sport_type":     "basketball",
            "game_mode":      "5v5",
            "game_format":    "competitive",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.372428,
            "user_lng":       121.031819,
        },
        "answer_key": "B",
    },
    {
        "query": {
            "sport_type":     "basketball",
            "game_mode":      "5v5",
            "game_format":    "practice",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.390952,
            "user_lng":       121.025714,
        },
        "answer_key": "B",
    },
    {
        "query": {
            "sport_type":     "volleyball",
            "game_mode":      "2v2",
            "game_format":    "friendly",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.419608,
            "user_lng":       121.043777,
        },
        "answer_key": "C",
    },
    {
        "query": {
            "sport_type":     "volleyball",
            "game_mode":      "2v2",
            "game_format":    "friendly",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.402130,
            "user_lng":       121.046993,
        },
        "answer_key": "C",
    },
    {
        "query": {
            "sport_type":     "volleyball",
            "game_mode":      "2v2",
            "game_format":    "competitive",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.388868,
            "user_lng":       121.043873,
        },
        "answer_key": "C",
    },
    {
        "query": {
            "sport_type":     "volleyball",
            "game_mode":      "6v6",
            "game_format":    "competitive",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.372428,
            "user_lng":       121.031819,
        },
        "answer_key": "D",
    },
    {
        "query": {
            "sport_type":     "volleyball",
            "game_mode":      "6v6",
            "game_format":    "practice",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.390952,
            "user_lng":       121.025714,
        },
        "answer_key": "D",
    },
    {
        "query": {
            "sport_type":     "badminton",
            "game_mode":      "singles",
            "game_format":    "friendly",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.419608,
            "user_lng":       121.043777,
        },
        "answer_key": "E",
    },
    {
        "query": {
            "sport_type":     "badminton",
            "game_mode":      "singles",
            "game_format":    "friendly",
            "scheduled_time": "5:00 PM",
            "skill_level":    "advanced",
            "user_lat":       14.402130,
            "user_lng":       121.046993,
        },
        "answer_key": "N",
    },
    {
        "query": {
            "sport_type":     "badminton",
            "game_mode":      "singles",
            "game_format":    "competitive",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.388868,
            "user_lng":       121.043873,
        },
        "answer_key": "E",
    },
    {
        "query": {
            "sport_type":     "badminton",
            "game_mode":      "doubles",
            "game_format":    "competitive",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.372428,
            "user_lng":       121.031819,
        },
        "answer_key": "F",
    },
    {
        "query": {
            "sport_type":     "badminton",
            "game_mode":      "doubles",
            "game_format":    "practice",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.390952,
            "user_lng":       121.025714,
        },
        "answer_key": "F",
    },
    {
        "query": {
            "sport_type":     "tennis",
            "game_mode":      "singles",
            "game_format":    "friendly",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.419608,
            "user_lng":       121.043777,
        },
        "answer_key": "G",
    },
    {
        "query": {
            "sport_type":     "tennis",
            "game_mode":      "singles",
            "game_format":    "friendly",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.402130,
            "user_lng":       121.046993,
        },
        "answer_key": "G",
    },
    {
        "query": {
            "sport_type":     "tennis",
            "game_mode":      "singles",
            "game_format":    "competitive",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.388868,
            "user_lng":       121.043873,
        },
        "answer_key": "G",
    },
    {
        "query": {
            "sport_type":     "tennis",
            "game_mode":      "doubles",
            "game_format":    "competitive",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.372428,
            "user_lng":       121.031819,
        },
        "answer_key": "H",
    },
    {
        "query": {
            "sport_type":     "tennis",
            "game_mode":      "doubles",
            "game_format":    "practice",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.390952,
            "user_lng":       121.025714,
        },
        "answer_key": "H",
    },
    {
        "query": {
            "sport_type":     "pickleball",
            "game_mode":      "singles",
            "game_format":    "friendly",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.419608,
            "user_lng":       121.043777,
        },
        "answer_key": "I",
    },
    {
        "query": {
            "sport_type":     "pickleball",
            "game_mode":      "singles",
            "game_format":    "friendly",
            "scheduled_time": "5:00 PM",
            "skill_level":    "intermediate",
            "user_lat":       14.402130,
            "user_lng":       121.046993,
        },
        "answer_key": "O",
    },
    {
        "query": {
            "sport_type":     "pickleball",
            "game_mode":      "singles",
            "game_format":    "competitive",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.388868,
            "user_lng":       121.043873,
        },
        "answer_key": "I",
    },
    {
        "query": {
            "sport_type":     "pickleball",
            "game_mode":      "doubles",
            "game_format":    "competitive",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.372428,
            "user_lng":       121.031819,
        },
        "answer_key": "J",
    },
    {
        "query": {
            "sport_type":     "pickleball",
            "game_mode":      "doubles",
            "game_format":    "practice",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.390952,
            "user_lng":       121.025714,
        },
        "answer_key": "J",
    },
    {
        "query": {
            "sport_type":     "billiards",
            "game_mode":      "8-ball",
            "game_format":    "friendly",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.419608,
            "user_lng":       121.043777,
        },
        "answer_key": "K",
    },
    {
        "query": {
            "sport_type":     "billiards",
            "game_mode":      "8-ball",
            "game_format":    "friendly",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.402130,
            "user_lng":       121.046993,
        },
        "answer_key": "K",
    },
    {
        "query": {
            "sport_type":     "billiards",
            "game_mode":      "8-ball",
            "game_format":    "competitive",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.388868,
            "user_lng":       121.043873,
        },
        "answer_key": "K",
    },
    {
        "query": {
            "sport_type":     "billiards",
            "game_mode":      "9-ball",
            "game_format":    "competitive",
            "scheduled_time": "11:00 AM",
            "skill_level":    "beginner",
            "user_lat":       14.372428,
            "user_lng":       121.031819,
        },
        "answer_key": "No Lobbies",
    },
    {
        "query": {
            "sport_type":     "billiards",
            "game_mode":      "9-ball",
            "game_format":    "practice",
            "scheduled_time": "5:00 PM",
            "skill_level":    "beginner",
            "user_lat":       14.390952,
            "user_lng":       121.025714,
        },
        "answer_key": "L",
    },
]


def get_distance_km(user_lat, user_lng, facility_lat, facility_lng):
    R    = 6371
    lat1 = math.radians(user_lat)
    lat2 = math.radians(facility_lat)
    lng1 = math.radians(user_lng)
    lng2 = math.radians(facility_lng)
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a    = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    c    = 2 * math.asin(math.sqrt(a))
    return round(R * c, 2)


def get_soft_set(data):
    result = set()
    for field in ["game_format", "scheduled_time"]:
        value = data.get(field, "")
        if value != "":
            result.add(value.strip().lower())
    return result


def skill_rank(skill_level):
    skill_order = {
        "beginner":     0,
        "intermediate": 1,
        "advanced":     2,
    }
    return skill_order.get(skill_level.strip().lower(), 0)  # unknown skill defaults to beginner


# runs the hybrid algo: hard constraints -> jaccard + skill-gap lexicographic sort
def run_hybrid(query, lobbies):
    filtered = []
    for lobby in lobbies:
        lobby_sport = lobby.get("sport_type", "").strip().lower()
        lobby_mode  = lobby.get("game_mode", "").strip().lower()

        if lobby_sport != query["sport_type"].strip().lower():
            continue
        if lobby_mode != query["game_mode"].strip().lower():
            continue

        facility_lat = lobby.get("facility_lat")
        facility_lng = lobby.get("facility_lng")

        if facility_lat is None or facility_lng is None:
            continue

        dist = get_distance_km(query["user_lat"], query["user_lng"], facility_lat, facility_lng)

        if dist > 5.0:
            continue

        lobby["distance_km"] = dist
        filtered.append(lobby)

    if not filtered:
        return [], []

    user_set        = get_soft_set(query)
    user_skill_rank = skill_rank(query.get("skill_level", ""))
    scored = []

    for lobby in filtered:
        lobby_set     = get_soft_set(lobby)
        intersection  = user_set & lobby_set
        union         = user_set | lobby_set
        jaccard_score = round(len(intersection) / len(union), 4) if union else 0.0

        lobby_skill_rank = skill_rank(lobby.get("skill_level", ""))
        skill_gap         = abs(user_skill_rank - lobby_skill_rank)

        scored.append({
            "lobby_id":      lobby["lobby_id"],
            "lobby_name":    lobby.get("lobby_name", ""),
            "jaccard_score": jaccard_score,
            "skill_gap":     skill_gap,
            "distance_km":   lobby.get("distance_km", 0),
        })

    # sort by skill closeness first, then jaccard score as tiebreaker
    scored.sort(key=lambda x: (x["skill_gap"], -x["jaccard_score"]))
    return scored, filtered


# runs plain jaccard across every lobby, no hard filtering, no skill ranking — the baseline for comparison
def run_vanilla(query, lobbies):
    user_set = get_soft_set(query)
    scored   = []

    for lobby in lobbies:
        lobby_set     = get_soft_set(lobby)
        intersection  = user_set & lobby_set
        union         = user_set | lobby_set
        jaccard_score = round(len(intersection) / len(union), 4) if union else 0.0

        scored.append({
            "lobby_id":   lobby.get("lobby_id", ""),
            "lobby_name": lobby.get("lobby_name", ""),
            "jaccard_score": jaccard_score,
        })

    scored.sort(key=lambda x: x["jaccard_score"], reverse=True)
    return scored


# runs both algos for eval
all_lobby_ids  = [lobby["lobby_id"] for lobby in LOBBIES]
scenario_number = 0

for scenario in SCENARIOS:

    scenario_number = scenario_number + 1
    query           = scenario["query"]
    answer_key      = scenario["answer_key"]

    print("\n" + "-" * 60)
    print("SCENARIO " + str(scenario_number))
    print("Sport: " + query["sport_type"])
    print("Game Mode: " + query["game_mode"])
    print("Game Format: " + query["game_format"])
    print("Time: " + query["scheduled_time"])
    print("Skill: " + query["skill_level"])
    print("Answer Key: " + answer_key)

    # run hybrid
    hybrid_results, filtered_lobbies = run_hybrid(query, LOBBIES)

    filtered_ids = []
    for lobby in filtered_lobbies:
        filtered_ids.append(lobby["lobby_id"])

    invalid_ids = []
    for lobby_id in all_lobby_ids:
        if lobby_id not in filtered_ids:
            invalid_ids.append(lobby_id)

    print("\nHYBRID: Filtered (valid candidates): " + str(filtered_ids))

    if len(hybrid_results) == 0:
        print("HYBRID: No results returned.")
        hybrid_top1 = "No Lobbies"
    else:
        for idx in range(len(hybrid_results)):
            r = hybrid_results[idx]
            print("Rank " + str(idx + 1) + ": " + r["lobby_id"] + " - " + r["lobby_name"] + " | Jaccard: " + str(r["jaccard_score"]) + " | Skill Gap: " + str(r["skill_gap"]) + " | Dist: " + str(r["distance_km"]) + " km")
        hybrid_top1 = hybrid_results[0]["lobby_id"]

    print("HYBRID Top-1: " + hybrid_top1 + " (Answer Key: " + answer_key + ")")

    # run vanilla
    vanilla_results = run_vanilla(query, LOBBIES)

    print("\nVANILLA Top 3 (no filtering, no skill):")
    if len(vanilla_results) == 0:
        print("No results returned.")
    else:
        top_3 = min(3, len(vanilla_results))
        for idx in range(top_3):
            r = vanilla_results[idx]
            print("Rank " + str(idx + 1) + ": " + r["lobby_id"] + " - " + r["lobby_name"] + " | Jaccard: " + str(r["jaccard_score"]))
        print("VANILLA Top-1: " + vanilla_results[0]["lobby_id"] + " (Answer Key: " + answer_key + ")")

print("\n" + "=" * 60)