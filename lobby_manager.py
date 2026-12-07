import firebase_admin
from firebase_admin import credentials, firestore
# TODO - Cleanups
#      - logic checking
#      - variable names checking
#      

def main():
    print("Welcome!")
    db = db_connection()

    # login for simulation
    global current_user # session var
    name = input("Enter your name: ").strip() # accepts only the user name
    users = db.collection("users").where("name", "==", name).limit(1).get()
 
    if not users:
        print("User not found! Get out")
        return 
 
    user = users[0]
    data = user.to_dict()
    current_user = {
        "user_id": user.id,
        "name": data["name"],
        "skill_level": data["skill_level"]
    }
 
    print("Logged in as: " + current_user['name'])
    
    while True:
        print("Lobby manager, and welcome " + current_user["name"])
        print("1. Create Lobby")
        print("2. Join Lobby")
        print("3. Leave Lobby")
        print("4. Close Lobby")
        print("5. get out")

        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            create_lobby(db, current_user)
        elif choice == "2":
            join_lobby(db, current_user)
        elif choice == "3":
            leave_lobby(db, current_user)
        elif choice == "4":
            close_lobby(db, current_user)
        elif choice == "5":
            print("gudbye")
            break

# firebase connection loccaly
def db_connection():
    if not firebase_admin._apps:
        cred = credentials.Certificate('config/serviceAccountKey.json')
        firebase_admin.initialize_app(cred)

    db = firestore.client()
    print("Connected!")
    return db

# fetchs all the facility and gets the needed fields only
def get_facilities_collection(db):
    docs = db.collection("facilities").stream()

    facilities= []
    for doc in docs:                              
        data = doc.to_dict()
        facilities.append({
            "facility_id": doc.id,
            "name": data["name"],
            "sport_type": data["sport_type"],
            "operating_hours": data["operating_hours"]           
        })

    if not facilities:
        print("No facilities found!")
        return None
    
    # after fetching, choose a facility to create a lobby
    # should probably be removed before integration to android studs
    print("\nAvailable Facilities:")
    count = 1
    for f in facilities:
        print(str(count) + ". " + f['name'] + " | sports: " + str(f["sport_type"]) + ", operating hours: " + str(f["operating_hours"]))
        count += 1
 
    choice = int(input("\nSelect a facility: ").strip()) - 1
 
    if choice < 0 or choice >= len(facilities):
        print("Invalid choice!")
        return None
 
    selected = facilities[choice]
    print(f"Selected facility: {selected['name']}")
 
    return {
        "facility_id": selected["facility_id"],
        "name": selected["name"]
    }

# lobby creation
# fetches all the active facilities and lets you choose one -> input lobby creation user inputs -> 
# time verification and then lobby document creation -> add to lobbies collections
def create_lobby(db, current_user):
    facility = get_facilities_collection(db)

    if not facility:
        print("Cannot create lobby!")
        return

    lobby_name = input("Enter lobby name (press enter to use default): ").strip()
    if lobby_name == "":
        lobby_name = current_user["name"] + "'s Lobby"

    sport_type = input("Enter what sport the lobby is for: ").strip().lower()
    game_mode = input("Enter game mode (Casual or competitive): ").strip().lower()
    game_format = input("Enter game format (5v5/1v5/2v2): ").strip()
    players_required = int(input("Enter required players: ").strip())
    time = input("Enter game time (ex: 3:00 AM/PM): ").strip() 

    if "AM" not in time.upper() and "PM" not in time.upper():
        print("Invalid time format! Please include AM or PM (e.g. 3:00 PM)")
        return

    # lobby document creation
    lobby_data = {
        "lobby_name": lobby_name,
        "created_by": current_user["user_id"],       # from user session
        "facility_id": facility["facility_id"], # from selected facility
        "skill_level": current_user["skill_level"],   # from user session
        "sport_type": sport_type,
        "game_mode": game_mode,
        "game_format": game_format,
        "scheduled_time": time,
        "required_players": players_required,
        "status": "active",
    }

    lobby_added = db.collection("lobbies").add(lobby_data)
    lobby_id = lobby_added[1].id

    
    print("lobby created!")
    print(f"Lobby ID:         {lobby_id}")
    print(f"Created by:       {current_user['name']} ({current_user['user_id']})")
    print(f"Facility:         {facility['name']} ({facility['facility_id']})")
    print(f"Skill Level:      {current_user['skill_level']}")
    print(f"Sport Type:       {sport_type}")
    print(f"Game Mode:        {game_mode}")
    print(f"Game Format:      {game_format}")
    print(f"Scheduled Time:   {time}")
    print(f"Players Required: {players_required}")
    print(f"Status:           active")

# lets another user join an active lobby
# fetches all active lobbies -> append to the available list -> show active lobbies and prompts to choose one ->
# gets the chosen lobby by referencing its lobby_id -> verification if the lobby is active, still has slots -> and is not created by the current user
# -> - 1 to required_players
def join_lobby(db, current_user):

    # fetch and print out the lobbies collection to choose
    lobbies = db.collection("lobbies").where("status", "==", "active").stream()
    available = []
    for doc in lobbies:
        data = doc.to_dict()
        available.append({
            "lobby_id": doc.id,
            "lobby_name": data["lobby_name"],
            "sport_type": data["sport_type"],
            "game_mode": data["game_mode"],
            "game_format": data["game_format"],
            "scheduled_time": data["scheduled_time"],
            "required_players": data["required_players"]
        })

    if not available:
        print("No active lobbies found!")
        return

    # show all active lobbies so the user can pick one
    print("\nAvailable Lobbies:")
    count = 1
    for l in available:
        print(str(count) + ". " + l["sport_type"].title() + " | " + l["game_mode"] + " | " + l["game_format"] + " | " + l["scheduled_time"] + " | Slots: " + str(l["required_players"]))
        count += 1

    choice = int(input("\nSelect a lobby: ").strip()) - 1

    if choice < 0 or choice >= len(available):
        print("Invalid choice!")
        return

    selected = available[choice] # chosen lobby is here
    lobby_id = selected["lobby_id"] # get the lobby id

    # get lobby
    lobby_to_join = db.collection("lobbies").document(lobby_id)
    data = lobby_to_join.get().to_dict()

    # check if lobby is still active
    if data["status"] != "active":
        print("Lobby is not active!")
        return

    # check if lobby still has slots
    if data["required_players"] <= 0:
        print("Lobby is already full!")
        return
    
    # check if host is trying to enter the lobby
    if data["created_by"] == current_user["user_id"]:
        print("You can't join your own lobby!")
        return

    new_player = data["required_players"] - 1

    lobby_to_join.update({
        "required_players": new_player,
        "status": "closed" if new_player == 0 else "active"
    })

    print(current_user["name"] + " joined lobby " + lobby_id + "!")
    print("Slots remaining: " + str(new_player))

# lets a user to leave a lobby. if host prompts this, will delete the whole lobby
# fetch and append to availble lobbies to the list -> prompts the user to pick one of the available lobbies to leave ->
# gets the chosen lobby to leave -> verify if its the host trying to leave the lobby -> if not, required_players + 1
def leave_lobby(db, current_user):
    lobbies = db.collection("lobbies").where("status", "==", "active").stream()

    available = []
    for doc in lobbies:
        data = doc.to_dict()
        available.append({
            "lobby_id": doc.id,
            "lobby_name": data["lobby_name"],
            "sport_type": data["sport_type"],
            "game_mode": data["game_mode"],
            "game_format": data["game_format"],
            "scheduled_time": data["scheduled_time"],
            "required_players": data["required_players"]
        })

    if not available:
        print("No active lobbies found!")
        return

    print("\nActive Lobbies:")
    count = 1
    for l in available:
        print(str(count) + ". " + l["sport_type"].title() + " | " + l["game_mode"] + " | " + l["game_format"] + " | " + l["scheduled_time"] + " | Slots: " + str(l["required_players"]))
        count += 1

    choice = int(input("\nSelect a lobby to leave: ").strip()) - 1
    if choice < 0 or choice >= len(available):
        print("Invalid choice!")
        return

    selected = available[choice]
    lobby_id = selected["lobby_id"]

    lobby_to_leave = db.collection("lobbies").document(lobby_id)
    data = lobby_to_leave.get().to_dict()

    if data["created_by"] == current_user["user_id"]:
        print("You are the host. Leaving will delete the lobby!")
        confirm = input("Are you sure? (y/n): ").strip().lower()
        if confirm == "y":
            lobby_to_leave.delete()
            print("Lobby has been deleted.")
            return

    new_slots = data["required_players"] + 1

    lobby_to_leave.update({
        "required_players": new_slots,
        "status": "active"
    })

    print(current_user["name"] + " left lobby " + lobby_id + ".")
    print("Slots remaining: " + str(new_slots))

# changes the lobby status to closed, not letting any players to join. idk if needed pa ba
# fetch all active lobbies that has the same current user id and the created by id -> append to the list -> choose one to close lobby
# change status to closed = other users now can't join to the closed lobby
def close_lobby(db, current_user):
    lobbies = db.collection("lobbies").where("created_by", "==", current_user["user_id"]).where("status", "==", "active").stream()

    my_lobbies = []
    for doc in lobbies:
        data = doc.to_dict()
        my_lobbies.append({
            "lobby_name": data["lobby_name"],
            "lobby_id": doc.id,
            "sport_type": data["sport_type"],
            "game_mode": data["game_mode"],
            "game_format": data["game_format"],
            "scheduled_time": data["scheduled_time"],
            "required_players": data["required_players"]
        })

    if not my_lobbies:
        print("You have no active lobbies!")
        return

    print("\nYour Active Lobbies:")
    count = 1
    for l in my_lobbies:
        print(str(count) + ". " + l["sport_type"].title() + " | " + l["game_mode"] + " | " + l["game_format"] + " | " + l["scheduled_time"] + " | Slots: " + str(l["required_players"]))
        count += 1

    choice = int(input("\nSelect a lobby to close: ").strip()) - 1
    if choice < 0 or choice >= len(my_lobbies):
        print("Invalid choice!")
        return

    selected = my_lobbies[choice]
    lobby_id = selected["lobby_id"]

    lobby_to_close = db.collection("lobbies").document(lobby_id)
    lobby_to_close.update({"status": "closed"})
    print("Lobby " + lobby_id + " has been closed.")

if __name__ == "__main__":
    main()