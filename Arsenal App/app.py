"""
Arsenal Player Analysis App
---------------------------
Streamlit web app για:
- Heat maps
- Shot maps
- Σύγκριση 2 παικτών
Δεδομένα: StatsBomb Open Data
"""

# =========================
# Imports
# =========================
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from mplsoccer import Pitch
from statsbombpy import sb

# =========================
# Streamlit page config
# =========================
st.set_page_config(
    page_title="Arsenal Player Analysis",
    layout="wide"
)

st.title("🔴 Arsenal Player Analysis (Premier League)")

# =========================
# Load competitions
# =========================
@st.cache_data
def load_competitions():
    return sb.competitions()

comps = load_competitions()

# Premier League μόνο
pl = comps[comps["competition_name"] == "Premier League"]

# =========================
# Season selector
# =========================
season_map = {
    f"{row['season_name']}": row["season_id"]
    for _, row in pl.iterrows()
}

season_name = st.selectbox(
    "Select Season",
    options=list(season_map.keys())
)

season_id = season_map[season_name]

# =========================
# Load matches
# =========================
@st.cache_data
def load_matches(season_id):
    return sb.matches(
        competition_id=2,
        season_id=season_id
    )

matches = load_matches(season_id)

# Arsenal matches only
arsenal_matches = matches[
    (matches["home_team"] == "Arsenal") |
    (matches["away_team"] == "Arsenal")
]

# =========================
# Load events
# =========================
@st.cache_data
def load_events(match_ids):
    events = []
    for m in match_ids:
        ev = sb.events(match_id=m)
        ev["match_id"] = m
        events.append(ev)
    return pd.concat(events, ignore_index=True)

events = load_events(arsenal_matches["match_id"].tolist())

# Κρατάμε μόνο events με location
events = events[events["location"].notnull()]

# Arsenal μόνο
events = events[events["team"] == "Arsenal"]

# =========================
# Player dropdowns (searchable)
# =========================
players = sorted(events["player"].dropna().unique())

col1, col2 = st.columns(2)

with col1:
    player1 = st.selectbox(
        "Select Player",
        options=[""] + players
    )

with col2:
    player2 = st.selectbox(
        "Compare With (optional)",
        options=[""] + players
    )

# =========================
# Plot helpers
# =========================
def draw_heatmap(df, title):
    pitch = Pitch(
        pitch_type="statsbomb",
        line_color="#222",
        line_zorder=2
    )

    fig, ax = pitch.draw(figsize=(8, 6))
    pitch.kdeplot(
        df["location"].str[0],
        df["location"].str[1],
        ax=ax,
        cmap="magma",
        fill=True,
        alpha=0.9
    )
    ax.set_title(title)
    return fig


def draw_shotmap(df, title):
    pitch = Pitch(
        pitch_type="statsbomb",
        line_color="black"
    )
    fig, ax = pitch.draw(figsize=(8, 6))
    pitch.scatter(
        df["location"].str[0],
        df["location"].str[1],
        s=80,
        ax=ax
    )
    ax.set_title(title)
    return fig

# =========================
# Buttons
# =========================
colb1, colb2, colb3 = st.columns(3)

heatmap_btn = colb1.button("🔥 Heatmap")
shotmap_btn = colb2.button("🎯 Shotmap")
compare_btn = colb3.button("⚔️ Compare")

# =========================
# Output section
# =========================
if player1:

    p1_events = events[events["player"] == player1]

    if heatmap_btn:
        fig = draw_heatmap(
            p1_events,
            f"{player1} – Heatmap"
        )
        st.pyplot(fig)

        st.download_button(
            "⬇️ Export Heatmap PNG",
            data=fig_to_png(fig),
            file_name=f"{player1}_heatmap.png",
            mime="image/png"
        )

    if shotmap_btn:
        shots = p1_events[p1_events["type"] == "Shot"]
        fig = draw_shotmap(
            shots,
            f"{player1} – Shot Map"
        )
        st.pyplot(fig)

    if compare_btn and player2:
        p2_events = events[events["player"] == player2]

        pitch = Pitch(pitch_type="statsbomb")
        fig, ax = pitch.draw(figsize=(8, 6))

        pitch.kdeplot(
            p1_events["location"].str[0],
            p1_events["location"].str[1],
            ax=ax,
            cmap="Reds",
            alpha=0.6,
            fill=True
        )
		
        pitch.kdeplot(
            p2_events["location"].str[0],
            p2_events["location"].str[1],
            ax=ax,
            cmap="Blues",
            alpha=0.6,
            fill=True
        )

        ax.set_title(f"{player1} (Red) vs {player2} (Blue)")
        st.pyplot(fig)

# =========================
# Footer
# =========================
st.markdown("---")
st.caption("Data: StatsBomb Open Data | Built with Streamlit")
