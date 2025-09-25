This is a small side project I built to practice SQL and make it a little more fun.
It uses a SQLite database with fake music listening sessions, and a Streamlit app to visualize my listening habits (minutes played, top artists, genre mix, etc).

How to Run:

1. Clone/Download this repo (ensure all files in same folder)
2. Install Requirements (In Terminal):
    pip install --upgrade pip
    pip install streamlit pandas altair
3. Run the app (In Terminal):
    streamlit run app.py
    ## You should see a browser window pop un after running this command

Dataset structure

The database is vinyl_vibes.db. It has tables for users, artists, albums, tracks, and listening sessions. Sessions can have moods, tracks played, ets.

Main tables:
	•	users — listener profiles
	•	artists / albums / tracks — basic music catalog
	•	sessions — each listening session (with rating + notes)
	•	session_tracks — tracks played in a session, with how long they were played
    •   several more unused tables (session_moods, equipment_used, locations)

That’s it. The goal was to have something light, quirky, and still complex enough to show off joins, group-bys, and window functions in SQL while keeping the front-end simple.