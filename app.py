
import os, sqlite3, pandas as pd, numpy as np
import streamlit as st
import altair as alt

DB_PATH = os.path.join(os.path.dirname(__file__), "vinyl_vibes.db")

@st.cache_resource
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def q(sql, params=None):
    return pd.read_sql_query(sql, get_conn(), params=params or [])

st.set_page_config(page_title="Your Listening Tracker", layout="wide")

me = q("SELECT user_id, name FROM users ORDER BY user_id LIMIT 1")
if me.empty:
    st.error("No users found in the database.")
    st.stop()
ME_ID, ME_NAME = int(me.user_id.iloc[0]), me.name.iloc[0]

st.title("🎧 Listening Tracker")
st.caption(f"Profile: {ME_NAME}")

date_min = q("SELECT MIN(started_at) AS m FROM sessions WHERE user_id=?", [ME_ID]).m.iloc[0]
date_max = q("SELECT MAX(started_at) AS m FROM sessions WHERE user_id=?", [ME_ID]).m.iloc[0]
start, end = st.sidebar.date_input("Date range", value=(pd.to_datetime(date_min), pd.to_datetime(date_max)))

base_sql = '''
SELECT
  s.session_id, date(s.started_at) AS d, s.started_at, s.rating,
  st.played_sec, st.vibe_score,
  ar.name AS artist, al.title AS album_title, al.genre
FROM sessions s
JOIN session_tracks st ON s.session_id = st.session_id
JOIN tracks t ON st.track_id = t.track_id
JOIN albums al ON t.album_id = al.album_id
JOIN artists ar ON al.artist_id = ar.artist_id
WHERE s.user_id = ?
  AND date(s.started_at) BETWEEN ? AND ?
'''
df = q(base_sql, [ME_ID, str(start), str(end)])

if df.empty:
    st.info("No listening data for the selected date range.")
    st.stop()

total_minutes = (df.played_sec.sum())/60.0
unique_artists = df['artist'].nunique()
sessions = df['session_id'].nunique()
avg_rating = df.drop_duplicates('session_id')['rating'].mean()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Listening", f"{total_minutes:.0f} min")
k2.metric("Unique Artists", f"{unique_artists}")
k3.metric("Sessions", f"{sessions}")
k4.metric("Avg Session Rating", f"{avg_rating:.1f} / 10")

wk = df.copy()
wk['week'] = pd.to_datetime(wk['d']).dt.to_period('W').dt.start_time
wk = wk.groupby('week', as_index=False).agg(minutes=('played_sec', lambda s: s.sum()/60.0))

st.subheader("Listening Over Time")
line = alt.Chart(wk).mark_line(point=True).encode(
    x=alt.X('week:T', title='Week'),
    y=alt.Y('minutes:Q', title='Minutes Played'),
    tooltip=['week:T','minutes:Q']
).properties(title="Total Minutes Played per Week", width='container')
st.altair_chart(line, use_container_width=True)

top_artists = df.groupby('artist', as_index=False).agg(minutes=('played_sec', lambda s: s.sum()/60.0)).sort_values('minutes', ascending=False).head(10)
st.subheader("Top Artists")
bar = alt.Chart(top_artists).mark_bar().encode(
    x=alt.X('minutes:Q', title='Minutes Played'),
    y=alt.Y('artist:N', sort='-x', title='Artist'),
    tooltip=['artist:N','minutes:Q']
).properties(title="Top 10 Artists by Minutes Played", width='container')
st.altair_chart(bar, use_container_width=True)

genre_mix = df.groupby('genre', as_index=False).agg(minutes=('played_sec', lambda s: s.sum()/60.0))
genre_mix['share'] = genre_mix['minutes'] / genre_mix['minutes'].sum()
st.subheader("Genre Mix")
pie = alt.Chart(genre_mix).mark_arc(innerRadius=60).encode(
    theta=alt.Theta('share:Q', title='Share of Listening'),
    color=alt.Color('genre:N', title='Genre'),
    tooltip=['genre:N', alt.Tooltip('minutes:Q', title='Minutes'), alt.Tooltip('share:Q', title='Share', format='.0%')]
).properties(title="Share of Listening Time by Genre")
st.altair_chart(pie, use_container_width=True)

by_day = df.groupby('d', as_index=False).agg(minutes=('played_sec', lambda s: s.sum()/60.0))
by_day['d'] = pd.to_datetime(by_day['d'])
by_day['dow'] = by_day['d'].dt.day_name()
by_day['week'] = by_day['d'].dt.isocalendar().week.astype(int)
st.subheader("Daily Listening Heatmap")
heat = alt.Chart(by_day).mark_rect().encode(
    x=alt.X('week:O', title='ISO Week'),
    y=alt.Y('dow:N', title='Day of Week', 
            sort=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],
            axis=alt.Axis(labelAngle=0)),
    color=alt.Color('minutes:Q', title='Minutes'),
    tooltip=[alt.Tooltip('d:T', title='Date'),
             alt.Tooltip('minutes:Q', title='Minutes')]
).properties(title="Minutes Played by Day")
st.altair_chart(heat, use_container_width=True)


