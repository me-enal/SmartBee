import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import random
from ml_model import predict_bee_health

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="SmartBee",
    page_icon="🐝",
    layout="wide"
)

DB_NAME = "smartbee.db"

# --------------------------------
# 2. PROFESSIONAL THEME
# --------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #F5F7F2;
    color: #24352B;
}
.main h1, .main h2, .main h3, .main h4 {
    color: #173C32 !important;
    font-weight: 700;
}
[data-testid="stSidebar"] {
    background-color: #173C32;
}
[data-testid="stSidebar"] * {
    color: #F5F5E9 !important;
}
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E3E9DF;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #173C32 !important;
}
.stButton > button {
    background-color: #D9A441 !important;
    color: #173C32 !important;
    border: none !important;
    border-radius: 9px !important;
    font-weight: 600;
}
.stButton > button:hover {
    background-color: #C28D2C !important;
    color: #FFFFFF !important;
}
.stTextInput input, .stNumberInput input, .stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #26382F !important;
    border: 1px solid #D5DED3 !important;
    border-radius: 9px !important;
}
[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #26382F !important;
    border-color: #D5DED3 !important;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}
hr {
    border-color: #DDE5DA;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------
# 3. DATABASE FUNCTIONS
# --------------------------------

def get_connection():
    return sqlite3.connect(DB_NAME)


def create_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS hives (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hive_id TEXT UNIQUE NOT NULL,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                weight REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hive_id TEXT NOT NULL,
                temperature REAL,
                humidity REAL,
                weight REAL,
                bee_activity INTEGER,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def initialize_database():
    create_table()

    default_hives = [
        ("HIVE01", 34, 60, 30, "Healthy"),
        ("HIVE02", 35, 65, 32, "Healthy"),
        ("HIVE03", 40, 80, 25, "Attention"),
        ("HIVE04", 33, 55, 35, "Healthy")
    ]

    with get_connection() as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM hives"
        ).fetchone()[0]

        if count == 0:
            conn.executemany("""
                INSERT OR IGNORE INTO hives
                (hive_id, temperature, humidity, weight, status)
                VALUES (?, ?, ?, ?, ?)
            """, default_hives)


def add_hive(hive_id, temperature, humidity, weight, status):
    try:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO hives
                (hive_id, temperature, humidity, weight, status)
                VALUES (?, ?, ?, ?, ?)
            """, (hive_id, temperature, humidity, weight, status))
        return True
    except sqlite3.IntegrityError:
        return False


def get_all_hives():
    with get_connection() as conn:
        data = conn.execute("""
            SELECT hive_id, temperature, humidity,
                   weight, status, created_at
            FROM hives
            ORDER BY id
        """).fetchall()

    columns = [
        "Hive ID", "Temperature", "Humidity",
        "Weight", "Status", "Registered At"
    ]
    return pd.DataFrame(data, columns=columns)


def generate_sensor_readings():
    """Generate and save one simulated sensor reading per registered hive."""
    with get_connection() as conn:
        hives = conn.execute(
            "SELECT hive_id FROM hives"
        ).fetchall()

        for (hive_id,) in hives:
            temperature = round(random.uniform(32, 40), 2)
            humidity = round(random.uniform(50, 85), 2)
            weight = round(random.uniform(20, 40), 2)
            bee_activity = random.randint(100, 500)

            if temperature >= 39 or humidity >= 80:
                status = "Attention"
            else:
                status = "Healthy"

            conn.execute("""
                INSERT INTO sensor_readings
                (hive_id, temperature, humidity, weight, bee_activity)
                VALUES (?, ?, ?, ?, ?)
            """, (
                hive_id, temperature, humidity, weight, bee_activity
            ))

            conn.execute("""
                UPDATE hives
                SET temperature = ?, humidity = ?, weight = ?, status = ?
                WHERE hive_id = ?
            """, (temperature, humidity, weight, status, hive_id))

        return len(hives)


def get_sensor_history(hive_id):
    with get_connection() as conn:
        data = conn.execute("""
            SELECT recorded_at, temperature, humidity, weight, bee_activity
            FROM sensor_readings
            WHERE hive_id = ?
            ORDER BY id
        """, (hive_id,)).fetchall()

    columns = [
        "Time", "Temperature", "Humidity", "Weight", "Bee Activity"
    ]
    return pd.DataFrame(data, columns=columns)


def get_latest_bee_activity(hive_id):
    with get_connection() as conn:
        result = conn.execute("""
            SELECT bee_activity
            FROM sensor_readings
            WHERE hive_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (hive_id,)).fetchone()

    return result[0] if result else 0


# Initialize database before rendering pages
initialize_database()

# --------------------------------
# 4. SIDEBAR NAVIGATION
# --------------------------------

with st.sidebar:
    st.markdown("## 🐝 SmartBee")
    st.caption("Smart Beekeeping Monitoring System")
    st.divider()

    st.markdown("### MAIN MENU")
    page = st.radio(
        "Navigate",
        [
            "Overview",
            "Hive Management",
            "IoT Monitoring",
            "Digital Twin",
            "AI Bee Health",
            "Analytics"
        ],
        label_visibility="collapsed",
        key="main_navigation"
    )

    st.divider()
    st.markdown("### SYSTEM STATUS")
    st.success("Database Connected")
    st.caption("SmartBee | Major Project 2026")

# --------------------------------
# 5. PAGE CONTENT
# Each page has exactly one condition.
# --------------------------------

if page == "Overview":

    st.title("🐝 SmartBee Dashboard")
    st.subheader("Smart Beekeeping Monitoring System")
    st.write(
        "Monitor your apiary, analyse hive health "
        "and make intelligent beekeeping decisions."
    )

    df = get_all_hives()

    total = len(df)
    healthy = int((df["Status"] == "Healthy").sum()) if total else 0
    attention = int((df["Status"] == "Attention").sum()) if total else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Beehives", total)
    col2.metric("Healthy Hives", healthy)
    col3.metric("Attention Required", attention)

    st.divider()
    st.subheader("Recent Beehive Overview")

    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No beehives registered yet. Go to Hive Management to add one.")


elif page == "Hive Management":

    st.title("🐝 Hive Management")
    st.write("Register, view and monitor your beehives.")

    st.header("➕ Register a New Beehive")

    with st.form("hive_form", clear_on_submit=True):
        hive_id = st.text_input("Hive ID").strip()

        col1, col2 = st.columns(2)
        with col1:
            temperature = st.number_input(
                "Temperature (°C)",
                min_value=-20.0,
                max_value=60.0,
                value=35.0
            )
            humidity = st.number_input(
                "Humidity (%)",
                min_value=0.0,
                max_value=100.0,
                value=60.0
            )

        with col2:
            weight = st.number_input(
                "Hive Weight (kg)",
                min_value=0.0,
                value=30.0
            )
            status = st.selectbox(
                "Hive Status",
                ["Healthy", "Attention"]
            )

        submitted = st.form_submit_button("Add Hive")

    if submitted:
        if not hive_id:
            st.error("Please enter a Hive ID.")
        else:
            success = add_hive(
                hive_id, temperature, humidity, weight, status
            )
            if success:
                st.success(f"{hive_id} registered successfully!")
                st.rerun()
            else:
                st.error("This Hive ID already exists!")

    st.divider()
    st.header("🐝 Beehive Monitoring")

    df = get_all_hives()
    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.subheader("🌡️ Temperature Across Beehives")
        fig = px.bar(
            df,
            x="Hive ID",
            y="Temperature",
            color="Status",
            title="Temperature Across Beehives"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No registered beehives available.")


elif page == "IoT Monitoring":

    st.title("📡 IoT Sensor Monitoring")
    st.write(
        "Generate simulated sensor readings for all registered beehives "
        "and inspect their saved history."
    )

    if st.button("Generate New Sensor Readings"):
        generated_count = generate_sensor_readings()
        if generated_count:
            st.success(
                f"Successfully generated and saved readings for "
                f"{generated_count} beehive(s)."
            )
            st.rerun()
        else:
            st.warning("No beehives found. Register a beehive first.")

    st.divider()
    st.subheader("📊 Sensor History")

    iot_hives = get_all_hives()

    if not iot_hives.empty:
        selected_hive = st.selectbox(
            "Select Beehive",
            iot_hives["Hive ID"].tolist(),
            key="iot_hive_select"
        )

        history = get_sensor_history(selected_hive)

        if not history.empty:
            st.success(f"Total saved readings: {len(history)}")

            chart_data = history.copy()
            chart_data["Time"] = pd.to_datetime(
                chart_data["Time"], errors="coerce"
            )

            st.subheader("🌡️ Temperature History")
            temp_fig = px.line(
                chart_data,
                x="Time",
                y="Temperature",
                markers=True,
                title=f"Temperature History — {selected_hive}"
            )
            st.plotly_chart(temp_fig, use_container_width=True)

            st.subheader("💧 Humidity History")
            humidity_fig = px.line(
                chart_data,
                x="Time",
                y="Humidity",
                markers=True,
                title=f"Humidity History — {selected_hive}"
            )
            st.plotly_chart(humidity_fig, use_container_width=True)

            st.subheader("⚖️ Weight History")
            weight_fig = px.line(
                chart_data,
                x="Time",
                y="Weight",
                markers=True,
                title=f"Weight History — {selected_hive}"
            )
            st.plotly_chart(weight_fig, use_container_width=True)

            st.subheader("Latest Sensor Readings")
            st.dataframe(
                history.tail(10).iloc[::-1],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info(
                "No sensor readings are saved for this hive yet. "
                "Click Generate New Sensor Readings."
            )
    else:
        st.warning("Please register a beehive first.")


elif page == "Digital Twin":

    st.title("🐝 Digital Twin")
    st.write(
        "Virtual representation of each beehive based on its "
        "latest available sensor readings."
    )

    twin_df = get_all_hives()

    if not twin_df.empty:
        selected_twin = st.selectbox(
            "Select Beehive for Digital Twin",
            twin_df["Hive ID"].tolist(),
            key="digital_twin_select"
        )

        twin = twin_df[
            twin_df["Hive ID"] == selected_twin
        ].iloc[0]

        st.subheader(f"Virtual Beehive: {selected_twin}")

        if twin["Status"] == "Healthy":
            st.success("Hive Status: Healthy")
        else:
            st.warning("Hive Status: Attention Required")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("🌡️ Temperature", f"{twin['Temperature']} °C")
        col2.metric("💧 Humidity", f"{twin['Humidity']} %")
        col3.metric("⚖️ Hive Weight", f"{twin['Weight']} kg")
        col4.metric("🐝 Bee Activity", get_latest_bee_activity(selected_twin))

        st.divider()
        st.subheader("Digital Twin Summary")
        st.write(f"**Hive ID:** {selected_twin}")
        st.write(f"**Current Status:** {twin['Status']}")
        st.write(
            "This virtual hive profile represents the latest "
            "available sensor information."
        )
    else:
        st.info("Register a beehive to create its Digital Twin.")


elif page == "AI Bee Health":

    st.title("🤖 AI Bee Health Prediction")
    st.write(
        "Machine Learning-based analysis of beehive sensor readings."
    )

    twin_df = get_all_hives()

    if not twin_df.empty:
        ml_hive = st.selectbox(
            "Select Hive for Health Prediction",
            twin_df["Hive ID"].tolist(),
            key="ml_hive_select"
        )

        ml_data = twin_df[
            twin_df["Hive ID"] == ml_hive
        ].iloc[0]

        activity = get_latest_bee_activity(ml_hive)

        if st.button("Predict Bee Health"):
            prediction = predict_bee_health(
                ml_data["Temperature"],
                ml_data["Humidity"],
                ml_data["Weight"],
                activity
            )

            st.subheader("Prediction Result")
            if prediction == "Healthy":
                st.success("🐝 Predicted Status: Healthy")
                st.write(
                    "The model classifies this hive as Healthy. "
                    "Continue routine monitoring."
                )
            else:
                st.warning("⚠️ Predicted Status: At Risk")
                st.write(
                    "The model classifies this hive as At Risk. "
                    "Inspect the hive and verify its sensor readings."
                )

            st.caption(
                "Prototype prediction based on synthetic training data. "
                "Not a validated bee disease diagnosis."
            )

        st.divider()
        st.subheader("Current Sensor Inputs")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Temperature", f"{ml_data['Temperature']} °C")
        col2.metric("Humidity", f"{ml_data['Humidity']} %")
        col3.metric("Weight", f"{ml_data['Weight']} kg")
        col4.metric("Bee Activity", activity)
    else:
        st.info("Register a beehive before running a health prediction.")


elif page == "Analytics":

    st.title("📊 SmartBee Analytics")
    st.write("Compare current sensor conditions across all registered hives.")

    df = get_all_hives()

    if not df.empty:
        total = len(df)
        healthy = int((df["Status"] == "Healthy").sum())
        attention = int((df["Status"] == "Attention").sum())

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Hives", total)
        col2.metric("Healthy Hives", healthy)
        col3.metric("Attention Required", attention)

        st.divider()

        st.subheader("🌡️ Hive Temperature Analysis")
        temp_fig = px.bar(
            df,
            x="Hive ID",
            y="Temperature",
            color="Status",
            title="Temperature Across Beehives",
            labels={"Temperature": "Temperature (°C)"}
        )
        st.plotly_chart(temp_fig, use_container_width=True)

        st.subheader("💧 Hive Humidity Analysis")
        humidity_fig = px.bar(
            df,
            x="Hive ID",
            y="Humidity",
            color="Status",
            title="Humidity Across Beehives",
            labels={"Humidity": "Humidity (%)"}
        )
        st.plotly_chart(humidity_fig, use_container_width=True)

        st.subheader("⚖️ Hive Weight Analysis")
        weight_fig = px.bar(
            df,
            x="Hive ID",
            y="Weight",
            color="Status",
            title="Weight Across Beehives",
            labels={"Weight": "Weight (kg)"}
        )
        st.plotly_chart(weight_fig, use_container_width=True)

        st.divider()
        st.subheader("Hive Data Summary")
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No hive data available. Register a beehive first.")







