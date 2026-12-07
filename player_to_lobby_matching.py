import firebase_admin
from firebase_admin import credentials, firestore
from lobby_manager import join_lobby, create_lobby, leave_lobby, close_lobby
import math

current_user = None

def main():
    print("Welcome to FitFind!")
    db = db_connection()

    # login
    global current_user
    name = input("Enter your name: ").strip()
    users = db.collection("users").where("name", "==", name).limit(1).get()

    if not users:
        print("User not found!")
        return

    user = users[0]
    data = user.to_dict()
    current_user = {
        "user_id": user.id,
        "name": data["name"],
        "skill_level": data["skill_level"]
    }

    print("Logged in as: " + current_user["name"])

    while True:
        print("\n=== FitFind ===")
        print("1. View Active Lobbies")
        print("2. Find a Match (CB-JS)")
        print("3. Join Lobby")
        print("4. Create Lobby")
        print("5. Leave Lobby")
        print("6. Close Lobby")
        print("0. Exit")

        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            view_active_lobbies(db)

        elif choice == "2":
            sport = input("Enter sport type: ").strip().lower()
            game_mode = input("Enter game mode (Casual/Competitive): ").strip().lower()
            game_format = input("Enter game format: ").strip().lower()
            time = input("Enter preferred time (ex: 3:00 AM/PM): ").strip()

            if "AM" not in time.upper() and "PM" not in time.upper():
                print("Invalid time format! Please include AM or PM (e.g. 3:00 PM)")
                continue

            user_pref = {
                "sport_type": sport,       
                "game_mode": game_mode,          
                "user_lat": 14.4081,            
                "user_lng": 121.0415,            
                "game_format": game_format,      
                "scheduled_time": time 
            }

            find_match(db, user_pref)

        elif choice == "3":
            join_lobby(db, current_user)
            
        elif choice == "4":
            create_lobby(db, current_user)
            
        elif choice == "5":
            leave_lobby(db, current_user)

        elif choice == "6":
            close_lobby(db, current_user)

        elif choice == "0":
            print("Exiting...")
            break
        else:
            print("Invalid choice!")

# firebase connection loccaly
def db_connection():
    if not firebase_admin._apps:
        cred = credentials.Certificate('config/serviceAccountKey.json')
        firebase_admin.initialize_app(cred)

    db = firestore.client()
    print("Connected!")
    return db

# fetches all lobbies that are with an "active" status and print out
def view_active_lobbies(db):
    lobbies = db.collection("lobbies").where("status", "==", "active").stream()

    available = []
    for lobby in lobbies:
        field = lobby.to_dict()
        available.append({
            "lobby_id": lobby.id,
            "lobby_name": field["lobby_name"],
            "facility_id": field["facility_id"],
            "sport_type": field["sport_type"],
            "game_mode": field["game_mode"],
            "game_format": field["game_format"],
            "scheduled_time": field["scheduled_time"],
            "required_players": field["required_players"]
        })

    if not available:          
        print("No active lobbies found.")
        return

    print("\nActive Lobbies:")
    count = 1
    for l in available:
        print(str(count) + ". " + l["sport_type"].title() + " | " + l["game_mode"] + " | " + l["game_format"] + " | " + l["scheduled_time"] + " | Slots: " + str(l["required_players"]))
        count += 1

# calculates the distance between user and the facility in km
def get_distance_km(user_lat1,user_lng1, facility_lat2, facility_lng2):
    R = 6371  # radius of the earth in km

    # convert degrees to radians
    user_lat1 = math.radians(user_lat1)
    facility_lat2 = math.radians(facility_lat2)
    user_lng1 = math.radians(user_lng1)
    facility_lng2 = math.radians(facility_lng2)

    # haversine formula
    dlat = facility_lat2 - user_lat1
    dlng = facility_lng2 - user_lng1

    a = math.sin(dlat / 2) ** 2 + math.cos(user_lat1) * math.cos(facility_lat2) * math.sin(dlng / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))

    distance = R * c
    return round(distance, 2)


# get the facility location based from facility)
def get_facility_location(db, facility_id):
    facility = db.collection("facilities").document(facility_id).get()

    if not facility.exists:
        return None

    data = facility.to_dict()
    return {
        "lat": data["lat"],
        "lng": data["lng"]
    }

# filters the lobbies that doesn't match the user hard constraints: sport type, game mode, and near to the user
# compare all the active lobbies sport_type and game mode -> if it matches, get facility location and calculate its distance to the user and store the nearest.
def apply_hard_constraints(db, user_query, active_lobbies):
    hard_constraints = ["sport_type", "game_mode"]

    filtered = []
    for lobby in active_lobbies:
        # checks the active lobbies list, check if it matches the user preferred sports & game mode
        matched = True
        for field in hard_constraints:
            if lobby.get(field, "").strip().lower() == user_query.get(field, "").strip().lower():
                print("Lobby matched! " + field)
            else:
                # if it didn't matchd the user preferred sport_type, skip lobby
                print("Lobby did not match " + field)
                matched = False
                break

        if not matched:
            continue

        facility_location = get_facility_location(db, lobby["facility_id"]) # gets all facilities location
        distance_km = get_distance_km(user_query["user_lat"], user_query["user_lng"], facility_location["lat"], facility_location["lng"])

        if distance_km <= 5.0:
            lobby["distance_km"] = distance_km
            filtered.append(lobby)
            print(lobby["lobby_id"] + " passed | distance: " + str(distance_km) + " km")
        else:
            print("Lobby " + lobby["lobby_id"] + " did not pass")

    return filtered

# builds a set for the soft constraints from the input
def soft_set(query):
    soft_constraints = ["game_format", "scheduled_time"]
    result = set()

    # checks the given user/lobby query and extracts its soft constraints
    for field in soft_constraints:
        if field in query:
            if query[field] != "":
                result.add(query[field].strip().lower())
    
    return result

# applies the jaccard score for the user query and for all available lobbies
#   builds a soft_set for the user and lobby query -> gets the soft constraints of the queries and find the union and intersection ->
#   divide the intersection and union score to each other then jaccard score
def get_score(lobby):
    return lobby["jaccard_score"]

def compute_jaccard_score(filtered, user_query):
    user_set = soft_set(user_query)
    scored = []

    for lobby in filtered:
        lobby_set = soft_set(lobby)
        intersection = user_set & lobby_set
        union = user_set | lobby_set

        if len(union) == 0:
            jaccard_score = 0.0
        else:
            jaccard_score = len(intersection) / len(union)

        print("Lobby ID scored " + lobby["lobby_id"] + " = " + str(jaccard_score))
        lobby["jaccard_score"] = round(jaccard_score, 4)
        scored.append(lobby)

        scored = sorted(scored, key=get_score, reverse=True)

    return scored

# player-to-lobby algorithm. basically, the application of all of the functions
def find_match(db, user_query):
    print("I am finding the best lobbies for you right now!")
    print("Your query: " + str(user_query))

    available_lobbies = db.collection("lobbies").where("status", "==", "active").stream()
    active_lobbies = []
    for document in available_lobbies:
        lobby = document.to_dict()
        lobby["lobby_id"] = document.id
        active_lobbies.append(lobby)
    print("done getting all the lobbies")

    # Phase 1: Hard Constraints
    filtered = apply_hard_constraints(db, user_query, active_lobbies)

    # stop if no lobbies passed phase 1
    if len(filtered) == 0:
        print("No matching lobbies found!")
        return
    
    # Phase2: Jaccard Scoring
    top_lobbies = compute_jaccard_score(filtered, user_query)

    print("Best Lobbies for you!")
    count = 1
    for lobby in top_lobbies[:3]:
        print(str(count) + ". " + "ID " + lobby["lobby_id"])
        print("Sport: " + lobby["sport_type"])
        print("Game Mode: " + lobby["game_mode"])
        print("Game Format: " + lobby["game_format"])
        print("Slots: " + str(lobby["required_players"]))
        print("Jaccard Score: " + str(lobby["jaccard_score"]))
        print("Distance: " + str(lobby["distance_km"]))
        count += 1

        
if __name__ == "__main__":
    main()