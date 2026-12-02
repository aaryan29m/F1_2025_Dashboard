
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="F1 2025 Analytics",
    page_icon="🏎️",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background-color: #101014;
    color: white;
}
[data-testid="stSidebar"] {
    background-color: #19191f;
}
h1, h2, h3 {
    color: white;
}
.metric-card {
    background: #202027;
    padding: 20px;
    border-radius: 12px;
    border-left: 4px solid #E10600;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------

@st.cache_data
def load_data():

    df = pd.read_csv("f1_2025 (1).csv")
    dt = pd.read_csv("f1_2025_2.csv")

    df = df.drop(columns=["Unnamed: 0"], errors="ignore")
    dt = dt.drop(columns=["Unnamed: 0"], errors="ignore")

    ds = pd.concat([df, dt], ignore_index=True)

    ds["Points"] = pd.to_numeric(ds["Points"], errors="coerce")
    ds["Laps"] = pd.to_numeric(ds["Laps"], errors="coerce")

    return ds

ds = load_data()

# ---------------- SIDEBAR ----------------

st.sidebar.title("🏎️ F1 ANALYTICS")

page = st.sidebar.radio(
    "Navigation",
    [
        "Season Overview",
        "Driver Analysis",
        "Team Analysis",
        "Driver Comparison",
        "Team Comparison",
        "Race Analysis"
    ]
)

# ---------------- HEADER ----------------

st.title("🏁 FORMULA 1 | 2025")
st.caption("Complete Season Performance & Statistical Analysis")

# ---------------- COMMON FUNCTIONS ----------------

def metric_card(title, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <p style="color:#aaaaaa">{title}</p>
            <h2>{value}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

def style_chart():
    plt.style.use("dark_background")
    plt.rcParams["figure.facecolor"] = "#101014"
    plt.rcParams["axes.facecolor"] = "#101014"

# ---------------- SEASON OVERVIEW ----------------

if page == "Season Overview":

    st.header("Season Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Drivers", ds["FullName"].nunique())
    c2.metric("Teams", ds["TeamName"].nunique())
    c3.metric("Grand Prix", ds["Venue"].nunique())
    c4.metric("Total Points", f"{ds['Points'].sum():,.0f}")

    st.divider()

    left, right = st.columns(2)

    driver_points = (
        ds.groupby("FullName")["Points"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    team_points = (
        ds.groupby("TeamName")["Points"]
        .sum()
        .sort_values(ascending=False)
    )

    with left:
        st.subheader("Top 10 Drivers")

        fig, ax = plt.subplots(figsize=(9, 5))
        style_chart()

        sns.barplot(
            x=driver_points.values,
            y=driver_points.index,
            color="#E10600",
            ax=ax
        )

        ax.set_xlabel("Points")
        ax.set_ylabel("Driver")
        st.pyplot(fig)
        plt.close(fig)

    with right:
        st.subheader("Constructor Standings")

        fig, ax = plt.subplots(figsize=(9, 5))
        style_chart()

        sns.barplot(
            x=team_points.values,
            y=team_points.index,
            color="#E10600",
            ax=ax
        )

        ax.set_xlabel("Points")
        ax.set_ylabel("Team")
        st.pyplot(fig)
        plt.close(fig)

    st.subheader("Complete Driver Standings")

    standings = (
        ds.groupby("FullName")
        .agg(
            Team=("TeamName", "first"),
            Points=("Points", "sum"),
            Laps=("Laps", "sum"),
            Races=("Venue", "nunique")
        )
        .sort_values("Points", ascending=False)
        .reset_index()
    )

    standings.index = standings.index + 1

    st.dataframe(
        standings,
        use_container_width=True
    )


# ---------------- DRIVER ANALYSIS ----------------

elif page == "Driver Analysis":

    st.header("Driver Performance Analysis")

    drivers = sorted(ds["FullName"].dropna().unique())

    driver = st.selectbox("Select Driver", drivers)

    d = ds[ds["FullName"] == driver].copy()

    total_points = d["Points"].sum()
    total_laps = d["Laps"].sum()
    races = d["Venue"].nunique()
    avg_points = d.groupby("Venue")["Points"].sum().mean()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Points", f"{total_points:.0f}")
    c2.metric("Total Laps", f"{total_laps:.0f}")
    c3.metric("Races", races)
    c4.metric("Average Points", f"{avg_points:.2f}")

    st.divider()

    st.subheader(f"{driver} - Race Performance")

    race_data = d.groupby("Venue")["Points"].sum().reset_index()

    fig, ax = plt.subplots(figsize=(14, 5))
    style_chart()

    sns.lineplot(
        data=race_data,
        x="Venue",
        y="Points",
        marker="o",
        linewidth=2.5,
        color="#E10600",
        ax=ax
    )

    ax.tick_params(axis="x", rotation=75)
    ax.set_ylabel("Points")
    ax.set_xlabel("Grand Prix")

    st.pyplot(fig)
    plt.close(fig)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Points Distribution")

        fig, ax = plt.subplots(figsize=(7, 4))
        style_chart()

        sns.histplot(
            d["Points"].dropna(),
            bins=10,
            color="#E10600",
            ax=ax
        )

        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader("Race-wise Laps")

        fig, ax = plt.subplots(figsize=(7, 4))
        style_chart()

        sns.barplot(
            data=d.groupby("Venue")["Laps"].sum().reset_index(),
            x="Venue",
            y="Laps",
            color="#E10600",
            ax=ax
        )

        ax.tick_params(axis="x", rotation=75)
        st.pyplot(fig)
        plt.close(fig)

    st.subheader("Driver Race Data")
    st.dataframe(d, use_container_width=True)


# ---------------- TEAM ANALYSIS ----------------

elif page == "Team Analysis":

    st.header("Constructor Performance Analysis")

    teams = sorted(ds["TeamName"].dropna().unique())

    team = st.selectbox("Select Team", teams)

    t = ds[ds["TeamName"] == team].copy()

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Points", f"{t['Points'].sum():.0f}")
    c2.metric("Drivers", t["FullName"].nunique())
    c3.metric("Total Laps", f"{t['Laps'].sum():.0f}")

    st.divider()

    st.subheader("Team Driver Contribution")

    contribution = (
        t.groupby("FullName")["Points"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    style_chart()

    sns.barplot(
        x=contribution.values,
        y=contribution.index,
        color="#E10600",
        ax=ax
    )

    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Team Performance Across Races")

    race_data = t.groupby("Venue")["Points"].sum().reset_index()

    fig, ax = plt.subplots(figsize=(14, 5))
    style_chart()

    sns.lineplot(
        data=race_data,
        x="Venue",
        y="Points",
        marker="o",
        color="#E10600",
        ax=ax
    )

    ax.tick_params(axis="x", rotation=75)

    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Team Race Records")
    st.dataframe(t, use_container_width=True)


# ---------------- DRIVER COMPARISON ----------------

elif page == "Driver Comparison":

    st.header("Driver vs Driver")

    drivers = sorted(ds["FullName"].dropna().unique())

    col1, col2 = st.columns(2)

    with col1:
        d1 = st.selectbox("Driver 1", drivers, index=0)

    with col2:
        d2 = st.selectbox(
            "Driver 2",
            drivers,
            index=min(1, len(drivers)-1)
        )

    if d1 == d2:
        st.warning("Please select two different drivers.")

    else:
        a = ds[ds["FullName"] == d1]
        b = ds[ds["FullName"] == d2]

        comparison = pd.DataFrame({
            "Driver": [d1, d2],
            "Points": [a["Points"].sum(), b["Points"].sum()],
            "Laps": [a["Laps"].sum(), b["Laps"].sum()],
            "Races": [a["Venue"].nunique(), b["Venue"].nunique()]
        })

        st.dataframe(comparison, use_container_width=True)

        race_comparison = pd.concat([
            a.assign(Driver=d1),
            b.assign(Driver=d2)
        ])

        st.subheader("Points Per Grand Prix")

        fig, ax = plt.subplots(figsize=(14, 5))
        style_chart()

        sns.lineplot(
            data=race_comparison.groupby(
                ["Venue", "Driver"]
            )["Points"].sum().reset_index(),
            x="Venue",
            y="Points",
            hue="Driver",
            marker="o",
            ax=ax
        )

        ax.tick_params(axis="x", rotation=75)

        st.pyplot(fig)
        plt.close(fig)


# ---------------- TEAM COMPARISON ----------------

elif page == "Team Comparison":

    st.header("Constructor vs Constructor")

    teams = sorted(ds["TeamName"].dropna().unique())

    col1, col2 = st.columns(2)

    with col1:
        t1 = st.selectbox("Team 1", teams, index=0)

    with col2:
        t2 = st.selectbox(
            "Team 2",
            teams,
            index=min(1, len(teams)-1)
        )

    if t1 == t2:
        st.warning("Select two different teams.")

    else:
        a = ds[ds["TeamName"] == t1]
        b = ds[ds["TeamName"] == t2]

        comparison = pd.DataFrame({
            "Team": [t1, t2],
            "Points": [a["Points"].sum(), b["Points"].sum()],
            "Laps": [a["Laps"].sum(), b["Laps"].sum()],
            "Drivers": [
                a["FullName"].nunique(),
                b["FullName"].nunique()
            ]
        })

        st.dataframe(comparison, use_container_width=True)

        st.subheader("Team Points Comparison")

        fig, ax = plt.subplots(figsize=(9, 5))
        style_chart()

        sns.barplot(
            data=comparison,
            x="Team",
            y="Points",
            color="#E10600",
            ax=ax
        )

        st.pyplot(fig)
        plt.close(fig)


# ---------------- RACE ANALYSIS ----------------

elif page == "Race Analysis":

    st.header("Grand Prix Analysis")

    venues = sorted(ds["Venue"].dropna().unique())

    venue = st.selectbox("Select Grand Prix", venues)

    race = ds[ds["Venue"] == venue].copy()

    race = race.sort_values("Points", ascending=False)

    c1, c2, c3 = st.columns(3)

    c1.metric("Drivers", race["FullName"].nunique())
    c2.metric("Teams", race["TeamName"].nunique())
    c3.metric("Points Awarded", f"{race['Points'].sum():.0f}")

    st.divider()

    st.subheader(f"{venue} - Driver Performance")

    fig, ax = plt.subplots(figsize=(12, 6))
    style_chart()

    sns.barplot(
        data=race,
        x="Points",
        y="FullName",
        color="#E10600",
        ax=ax
    )

    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Race Results")
    st.dataframe(race, use_container_width=True)

# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    "<center>🏎️ F1 2025 Analytics Dashboard | Built with Python & Streamlit</center>",
    unsafe_allow_html=True
)
