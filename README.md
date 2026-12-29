# FitFind-Backend

FastAPI backend for [FitFind](https://github.com/ejeyyie/fitfind), an Android app for sports facility recommendation and player-to-lobby matching in Muntinlupa City. Thesis project at FEU Alabang | **FOR ARCHIVING PURPOSES ONLY**

## Overview

This service handles the logic behind FitFind: it receives requests from the Android app, runs the two hybrid algorithms against data in Firebase Firestore, and returns ranked results.

## Features & Services

- **User Authentication**: registration and login
- **Facility Recommender**: filters and ranks facilities with RB-W-KNN
- **Player-to-Lobby Matching**: filters and ranks lobbies with CB-JS
- **Lobby Manager**: create, view, and join lobbies
- **Road distance**: a two-pass approach, a Haversine buffer first and then the Google Routes API for accurate road distance

## Tech Stack
<div align="center">

| Layer | Technology |
|:---|:---|
| Backend | Python, FastAPI, hosted on Render |
| Maps and Routing | Google Maps SDK, Google Routes API |
| Database | Firebase Firestore |
| Images | Cloudinary |
| Design | Figma |

</div>               

## Algorithms

Both algorithms share a two-phase design: **filter first, then rank.**

### Rule-based Weighted KNN (Facility Recommendations Algorithm)

Standard KNN scores every facility equally, including irrelevant ones. RB-W-KNN fixes both problems.

1. **Rule-based filtering**: remove facilities that fail any hard constraint: sport type, maximum distance, or operating hours.
2. **Weighted KNN ranking**: score the remaining facilities with a weighted distance, then return the top K (K = 3), lowest score first.

<div align="center">

| Feature | Weight |
|---|---|
| Distance | 0.50 |
| Sport type | 0.30 |
| Operating hours | 0.20 |

</div>

The weights come from a pre-survey of sports participants.
<p align="center">
<img src="images/RBWKNN.png">
</p>

### Constraint-based Jaccard Similarity (Player-to-Lobby Matching Algorithm)

1. **Constraint filtering**
   - *Hard constraints*: sport type, game mode, and location (within 5 km, using Haversine distance)
   - *Soft constraints*: game format and scheduled time
2. **Ranking**: surviving lobbies are sorted by skill-level gap (closest first), then by Jaccard similarity score (highest first).

Skill level is deliberately kept out of the Jaccard computation, since Jaccard suits categorical attributes.

<p align="center">
<img src="images/CBJS.png">
</p>

## API Endpoints

<div align="center">

| Method | Endpoint | Description |
|---|---|---|
|`def register()`|`/register` | Used for new user registration |
|`def login()`|`/login` | Used for logging in |
|`def get_profile()`|`/profile/{user_id}` | Gets a users profile |
|`def get_facilities()`|`/facilities` | Gets all facilities|
|`def add_facility()`|`/add-facility` | Adds a new facility |
|`def edit_facility()`|`/edit-facility/{facility_id}` | Edits a registered facility |
|`def delete_facility()`|`/delete-facility/{facility_id}` | Deletes a registered facility|
|`def recommend_facility()`|`/recommend-facility` | Recommends a facility |
|`def create_lobby()`|`/create-lobby` | Creates a lobby |
|`def find_lobbies()`|`/find-lobbies` | Finds a match |
|`def get_all_lobbies()`|`/lobbies` | Gets all available lobbies |
|`def trigger_delete_expired()`|`/delete-expired` | Deletes expired available lobbies |

</div>

## Prerequisites

- Python 3.14
- A Firebase project with a service account
- A Google Maps Platform key with the Routes API enabled

## Evaluation

The algorithms were tested with simulated data, not live data, to check correctness and measure algorithm speed without network latency.

### Scripts

- `eval_recommender.py`: tests Hybrid RB-W-KNN against a Vanilla Weighted KNN baseline (10 pseudo facilities, 30 queries, 5 runs each for timing)
- `eval_matching.py`: tests Hybrid CB-JS against a Vanilla Pure Jaccard baseline (15 pseudo lobbies, 30 queries)

### Results

**Facility recommendation**

<div align="center">

| Metric | Hybrid | Vanilla | Threshold |
|---|---|---|---|
| Avg Precision@3 | 0.489 | 0.456 | **≥ 0.80 (not met)** |
| Avg response time | 3.649 ms | 1.967 ms | **≤ 2000 ms (met)** |
</div>

**Player-to-lobby matching**

<div align="center">

| Metric | Hybrid | Vanilla | Threshold |
|---|---|---|---|
| Filtering Accuracy | 100% | N/A | **100% (met)** |
| Top-1 Precision | 100% | 3.33% | **≥ 80% (hybrid met)** |
</div>

### Limitations of the Evaluation

- Small, hand-built datasets: 10 facilities and 15 lobbies. Sports with only one or two facilities cannot return three results, so Precision@3 could not reach 0.80 regardless of ranking quality.
- The hybrid's gain comes from filtering, and it is a few milliseconds slower than the baseline.
- Queries were simulated, not collected from real users.

## The Team That Made It Happen
***Jerome M. Crisostomo***  
BSCSSE | FEU-Alabang  
*UI/UX Design & Frontend Developer*

***Michael Dominic L. Liggayu***    
BSCSSE | FEU-Alabang  
*Documentation*  

***Christina Dave K. Salvador***    
BSCSSE | FEU-Alabang  
*Documentation*  

***Eric V. Tividad Jr.***  
BSCSSE | FEU-Alabang  
*Project Lead & Fullstack Developer*
 
***Jose Miguel B. Viado***    
BSCSSE | FEU-Alabang  
*Backend Developer*