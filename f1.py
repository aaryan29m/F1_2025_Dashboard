
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sb

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="F1 2025 Analytics",
    page_icon="🏎️",
    layout="wide"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0e0e12;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #191920;
}

.metric-box {
    background-color: #202027;
    padding: 20px;
    border-radius: 12px;
    border-left: 4px solid #E10600;
}

.metric-box h2 {
    color: white;
}

.metric-box p {
    color: #aaaaaa;
}

h1, h2, h3 {
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():

    ds = pd.read_csv("../F1_new/f1_2025.csv")

    ds = ds.drop(
        columns=["Unnamed: 0"],
        errors="ignore"
    )

    ds["Points"] = pd.to_numeric(
        ds["Points"], errors="coerce"
    )

    ds["Laps"] = pd.to_numeric(
        ds["Laps"], errors="coerce"
    )

    ds["Venue"] = ds["Venue"].fillna("Unknown")
    ds["TeamName"] = ds["TeamName"].fillna("Unknown")
    ds["FullName"] = ds["FullName"].fillna("Unknown")

    return ds


ds = load_data()


# ==========================================
# CHART SETTINGS
# ==========================================

def chart_style():

    plt.style.use("dark_background")

    plt.rcParams["figure.facecolor"] = "#0e0e12"
    plt.rcParams["axes.facecolor"] = "#0e0e12"


def show_metric(title, value):

    st.markdown(f"""
    <div class="metric-box">
        <p>{title}</p>
        <h2>{value}</h2>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🏎️ F1 ANALYTICS")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Season Overview",
        "Team Analysis",
        "Driver Analysis",
        "Driver Comparison"
    ]
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "FORMULA 1 | 2025 SEASON"
)


# ==========================================
# MAIN HEADER
# ==========================================

st.title("🏁 FORMULA 1 - 2025")

st.markdown(
    "### Season Performance & Statistical Dashboard"
)

st.markdown("---")


# ==========================================
# SEASON OVERVIEW
# ==========================================

if page == "Season Overview":

    st.header("Season Overview")

    total_drivers = ds["FullName"].nunique()
    total_teams = ds["TeamName"].nunique()
    total_races = ds["Venue"].nunique()
    total_points = ds["Points"].sum()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        show_metric("TOTAL DRIVERS", total_drivers)

    with c2:
        show_metric("TOTAL TEAMS", total_teams)

    with c3:
        show_metric("GRAND PRIX", total_races)

    with c4:
        show_metric("TOTAL POINTS", f"{total_points:.0f}")

    st.markdown("---")

    col1, col2 = st.columns(2)

    # TOP 10 DRIVERS

    with col1:

        st.subheader("🏆 Top 10 Drivers")

        top_drivers = (
            ds.groupby("FullName")["Points"]
            .sum()
            .nlargest(10)
            .sort_values()
        )

        fig, ax = plt.subplots(figsize=(9, 6))
        chart_style()

        sb.barplot(
            x=top_drivers.values,
            y=top_drivers.index,
            color="#E10600",
            ax=ax
        )

        ax.set_xlabel("Points")
        ax.set_ylabel("Driver")

        st.pyplot(fig)
        plt.close(fig)

    # CONSTRUCTOR STANDINGS

    with col2:

        st.subheader("🏎️ Constructor Standings")

        teams = (
            ds.groupby("TeamName")["Points"]
            .sum()
            .sort_values()
        )

        fig, ax = plt.subplots(figsize=(9, 6))
        chart_style()

        sb.barplot(
            x=teams.values,
            y=teams.index,
            color="#E10600",
            ax=ax
        )

        ax.set_xlabel("Points")
        ax.set_ylabel("Team")

        st.pyplot(fig)
        plt.close(fig)

    st.markdown("---")

    st.subheader("Driver Championship Table")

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


# ==========================================
# TEAM ANALYSIS
# ==========================================

elif page == "Team Analysis":

    st.header("🏎️ Constructor Analysis")

    teams = sorted(ds["TeamName"].unique())

    team = st.selectbox(
        "SELECT CONSTRUCTOR",
        teams
    )

    tm = ds[ds["TeamName"] == team].copy()

    # TEAM STATISTICS

    team_points = tm["Points"].sum()
    team_laps = tm["Laps"].sum()
    team_races = tm["Venue"].nunique()
    team_drivers = tm["FullName"].nunique()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        show_metric("TOTAL POINTS", f"{team_points:.0f}")

    with c2:
        show_metric("TOTAL LAPS", f"{team_laps:.0f}")

    with c3:
        show_metric("GRAND PRIX", team_races)

    with c4:
        show_metric("DRIVERS", team_drivers)

    st.markdown("---")

    # DRIVER CONTRIBUTION

    st.subheader("Driver Contribution")

    contribution = (
        tm.groupby("FullName")["Points"]
        .sum()
        .sort_values(ascending=False)
    )

    col1, col2 = st.columns(2)

    with col1:

        fig, ax = plt.subplots(figsize=(8, 5))
        chart_style()

        sb.barplot(
            x=contribution.values,
            y=contribution.index,
            color="#E10600",
            ax=ax
        )

        ax.set_xlabel("Points")
        ax.set_ylabel("Driver")

        st.pyplot(fig)
        plt.close(fig)

    with col2:

        st.write("### Points Distribution")

        fig, ax = plt.subplots(figsize=(7, 5))
        chart_style()

        ax.pie(
            contribution.values,
            labels=contribution.index,
            autopct="%1.1f%%",
            startangle=90
        )

        st.pyplot(fig)
        plt.close(fig)

    st.markdown("---")

    # TEAM RACE PERFORMANCE

    st.subheader("Team Performance Across Grand Prix")

    race_points = (
        tm.groupby("Venue")["Points"]
        .sum()
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(14, 5))
    chart_style()

    sb.lineplot(
        data=race_points,
        x="Venue",
        y="Points",
        marker="o",
        color="#E10600",
        linewidth=2.5,
        ax=ax
    )

    ax.tick_params(axis="x", rotation=90)
    ax.set_ylabel("Points")
    ax.set_xlabel("Grand Prix")

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("---")

    st.subheader("Complete Team Race Data")

    st.dataframe(
        tm,
        use_container_width=True
    )


# ==========================================
# DRIVER ANALYSIS
# ==========================================

elif page == "Driver Analysis":

    st.header("🏁 Driver Season Analysis")

    # TEAM SELECTION

    teams = sorted(ds["TeamName"].unique())

    team = st.selectbox(
        "SELECT TEAM",
        teams
    )

    tm = ds[ds["TeamName"] == team]

    # DRIVER SELECTION

    drivers = sorted(tm["FullName"].unique())

    driver = st.selectbox(
        "SELECT DRIVER",
        drivers
    )

    dr = tm[tm["FullName"] == driver].copy()

    st.markdown("---")

    st.subheader(f"{driver}")
    st.caption(f"Constructor: {team} | Season: 2025")

    # DRIVER STATISTICS

    points = dr["Points"].sum()
    laps = dr["Laps"].sum()
    races = dr["Venue"].nunique()
    avg_points = dr.groupby("Venue")["Points"].sum().mean()

    highest_points = dr.groupby("Venue")["Points"].sum().max()

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        show_metric("TOTAL POINTS", f"{points:.0f}")

    with c2:
        show_metric("TOTAL LAPS", f"{laps:.0f}")

    with c3:
        show_metric("GRAND PRIX", races)

    with c4:
        show_metric("AVG POINTS", f"{avg_points:.2f}")

    with c5:
        show_metric("BEST GP POINTS", f"{highest_points:.0f}")

    st.markdown("---")

    # RACE-WISE POINTS

    race_points = (
        dr.groupby("Venue")["Points"]
        .sum()
        .reset_index()
    )

    st.subheader("📈 Points Per Grand Prix")

    fig, ax = plt.subplots(figsize=(15, 5))
    chart_style()

    sb.barplot(
        data=race_points,
        x="Venue",
        y="Points",
        color="#E10600",
        ax=ax
    )

    ax.tick_params(axis="x", rotation=90)
    ax.set_xlabel("Grand Prix")
    ax.set_ylabel("Points")

    st.pyplot(fig)
    plt.close(fig)

    # POINTS TREND

    st.subheader("📊 Season Performance Trend")

    fig, ax = plt.subplots(figsize=(15, 5))
    chart_style()

    sb.lineplot(
        data=race_points,
        x="Venue",
        y="Points",
        marker="o",
        linewidth=2.5,
        color="#E10600",
        ax=ax
    )

    ax.tick_params(axis="x", rotation=90)
    ax.set_xlabel("Grand Prix")
    ax.set_ylabel("Points")

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("---")

    # LAPS ANALYSIS

    st.subheader("🏁 Laps Per Grand Prix")

    race_laps = (
        dr.groupby("Venue")["Laps"]
        .sum()
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(15, 5))
    chart_style()

    sb.barplot(
        data=race_laps,
        x="Venue",
        y="Laps",
        color="#E10600",
        ax=ax
    )

    ax.tick_params(axis="x", rotation=90)

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("---")

    # RACE RECORDS

    st.subheader("Complete Driver Race Records")

    st.dataframe(
        dr,
        use_container_width=True
    )


# ==========================================
# DRIVER COMPARISON
# ==========================================

elif page == "Driver Comparison":

    st.header("⚔️ Driver vs Driver")

    teams = sorted(ds["TeamName"].unique())

    col1, col2 = st.columns(2)

    with col1:

        team1 = st.selectbox(
            "TEAM 1",
            teams,
            key="team1"
        )

        drivers1 = sorted(
            ds[ds["TeamName"] == team1]["FullName"].unique()
        )

        driver1 = st.selectbox(
            "DRIVER 1",
            drivers1,
            key="driver1"
        )

    with col2:

        team2 = st.selectbox(
            "TEAM 2",
            teams,
            index=min(1, len(teams)-1),
            key="team2"
        )

        drivers2 = sorted(
            ds[ds["TeamName"] == team2]["FullName"].unique()
        )

        driver2 = st.selectbox(
            "DRIVER 2",
            drivers2,
            key="driver2"
        )

    if driver1 == driver2:

        st.warning("Please select two different drivers.")

    else:

        d1 = ds[ds["FullName"] == driver1]
        d2 = ds[ds["FullName"] == driver2]

        comparison = pd.DataFrame({
            "Driver": [driver1, driver2],
            "Team": [team1, team2],
            "Points": [
                d1["Points"].sum(),
                d2["Points"].sum()
            ],
            "Laps": [
                d1["Laps"].sum(),
                d2["Laps"].sum()
            ],
            "Races": [
                d1["Venue"].nunique(),
                d2["Venue"].nunique()
            ]
        })

        st.markdown("---")

        st.subheader("Comparison Statistics")

        st.dataframe(
            comparison,
            use_container_width=True
        )

        st.subheader("Points Comparison")

        fig, ax = plt.subplots(figsize=(10, 5))
        chart_style()

        sb.barplot(
            data=comparison,
            x="Driver",
            y="Points",
            color="#E10600",
            ax=ax
        )

        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Race-by-Race Comparison")

        race_comparison = pd.concat([
            d1.assign(Driver=driver1),
            d2.assign(Driver=driver2)
        ])

        race_comparison = (
            race_comparison.groupby(
                ["Venue", "Driver"]
            )["Points"]
            .sum()
            .reset_index()
        )

        fig, ax = plt.subplots(figsize=(15, 5))
        chart_style()

        sb.lineplot(
            data=race_comparison,
            x="Venue",
            y="Points",
            hue="Driver",
            marker="o",
            ax=ax
        )

        ax.tick_params(axis="x", rotation=90)

        st.pyplot(fig)
        plt.close(fig)


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <center>
    <h4>🏎️ F1 2025 SEASON ANALYTICS</h4>
    <p style="color:gray">
    Developed using Python | Pandas | Matplotlib |
    Seaborn | Streamlit
    </p>
    </center>
    """,
    unsafe_allow_html=True
)
