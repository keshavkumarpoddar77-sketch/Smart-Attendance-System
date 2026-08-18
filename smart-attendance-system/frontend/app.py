import os
import requests
import streamlit as st
import plotly.graph_objects as go

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AI Smart Attendance",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    /* ---------- GLOBAL ---------- */

    .stApp {
        background:
            radial-gradient(circle at 10% 10%, rgba(99,102,241,.12), transparent 30%),
            radial-gradient(circle at 90% 10%, rgba(14,165,233,.10), transparent 30%),
            #07111f;
        color: #f8fafc;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    header {
        background: transparent !important;
    }

    /* ---------- SIDEBAR ---------- */

    [data-testid="stSidebar"] {
        background: #0b1628;
        border-right: 1px solid rgba(255,255,255,.08);
    }

    [data-testid="stSidebar"] h1 {
        color: white;
    }

    /* ---------- HERO ---------- */

    .hero {
        padding: 55px 45px;
        border-radius: 28px;
        margin-bottom: 30px;

        background:
            linear-gradient(
                135deg,
                rgba(30,41,59,.96),
                rgba(15,23,42,.92)
            );

        border: 1px solid rgba(148,163,184,.18);

        box-shadow:
            0 20px 60px rgba(0,0,0,.25);
    }

    .hero-badge {
        display: inline-block;

        padding: 8px 16px;
        margin-bottom: 18px;

        border-radius: 999px;

        background: rgba(99,102,241,.15);
        border: 1px solid rgba(129,140,248,.35);

        color: #a5b4fc;

        font-size: 13px;
        font-weight: 700;
        letter-spacing: .5px;
    }

    .hero h1 {
        font-size: 52px;
        line-height: 1.08;
        margin: 5px 0 20px;
        color: white;
        font-weight: 800;
    }

    .hero h1 span {
        color: #818cf8;
    }

    .hero p {
        max-width: 760px;

        color: #94a3b8;

        font-size: 18px;
        line-height: 1.7;
    }

    /* ---------- FEATURE CARDS ---------- */

    .feature-container {
        display: flex;
        gap: 18px;
        margin-top: 30px;
    }

    .feature-card {
        flex: 1;

        padding: 20px;

        border-radius: 18px;

        background: rgba(255,255,255,.035);

        border: 1px solid rgba(255,255,255,.08);

        transition: .25s;
    }

    .feature-card:hover {
        transform: translateY(-4px);
        border-color: rgba(129,140,248,.4);
    }

    .feature-icon {
        font-size: 28px;
        margin-bottom: 8px;
    }

    .feature-title {
        font-weight: 700;
        color: white;
        font-size: 16px;
    }

    .feature-text {
        color: #94a3b8;
        font-size: 13px;
        margin-top: 5px;
    }

    /* ---------- KPI CARDS ---------- */

    .kpi {
        padding: 22px;

        border-radius: 20px;

        background: rgba(255,255,255,.035);

        border: 1px solid rgba(255,255,255,.08);

        min-height: 130px;
    }

    .kpi-title {
        color: #94a3b8;
        font-size: 14px;
    }

    .kpi-value {
        color: white;
        font-size: 32px;
        font-weight: 800;
        margin-top: 8px;
    }

    .kpi-icon {
        font-size: 25px;
    }

    /* ---------- SECTION ---------- */

    .section-title {
        color: white;
        font-size: 25px;
        font-weight: 750;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    /* ---------- STATUS ---------- */

    .status-online {
        padding: 10px 15px;
        border-radius: 12px;
        background: rgba(34,197,94,.12);
        color: #86efac;
        border: 1px solid rgba(34,197,94,.25);
        font-weight: 600;
    }

    .status-offline {
        padding: 10px 15px;
        border-radius: 12px;
        background: rgba(239,68,68,.12);
        color: #fca5a5;
        border: 1px solid rgba(239,68,68,.25);
        font-weight: 600;
    }

    /* ---------- BUTTONS ---------- */

    .stButton > button {
        border-radius: 12px;
        min-height: 44px;
        font-weight: 650;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# BACKEND CONFIG
# =========================================================

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://localhost:8000"
)

# =========================================================
# BACKEND CHECK
# =========================================================

def backend_status():

    try:

        response = requests.get(
            BACKEND_URL + "/",
            timeout=2
        )

        return response.status_code == 200

    except Exception:

        return False


backend_online = backend_status()

# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div style="
            padding:10px 5px 25px 5px;
            text-align:center;
        ">

        <div style="font-size:45px;">🎯</div>

        <h2 style="margin:0;color:white;">
            Smart Attendance
        </h2>

        <p style="color:#64748b;font-size:12px;">
            AI Powered Attendance System
        </p>

        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "🏠 Home",
            "📊 Dashboard",
            "👨‍🎓 Enroll Student",
            "📷 Live Attendance",
            "👥 Students",
            "📋 Attendance Records",
            "📈 Reports",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    if backend_online:

        st.markdown(
            '<div class="status-online">🟢 Backend Online</div>',
            unsafe_allow_html=True,
        )

    else:

        st.markdown(
            '<div class="status-offline">🔴 Backend Offline</div>',
            unsafe_allow_html=True,
        )

    st.caption(BACKEND_URL)

# =========================================================
# HOME
# =========================================================

if page == "🏠 Home":

    st.markdown(
        """
        <div class="hero">

            <div class="hero-badge">
                🤖 &nbsp; AI-POWERED ATTENDANCE MANAGEMENT
            </div>

            <h1>
                Smart Attendance.<br>
                <span>Powered by AI.</span>
            </h1>

            <p>
                Automate student attendance with real-time face recognition,
                intelligent verification, and powerful attendance analytics.
            </p>

            <div class="feature-container">

                <div class="feature-card">
                    <div class="feature-icon">📸</div>
                    <div class="feature-title">
                        Face Recognition
                    </div>
                    <div class="feature-text">
                        Real-time student verification
                    </div>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">⚡</div>
                    <div class="feature-title">
                        Instant Attendance
                    </div>
                    <div class="feature-text">
                        Fast and accurate attendance
                    </div>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">📊</div>
                    <div class="feature-title">
                        Smart Analytics
                    </div>
                    <div class="feature-text">
                        Attendance insights and reports
                    </div>
                </div>

            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-title">Quick Actions</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        if st.button(
            "👨‍🎓 Enroll Student",
            use_container_width=True,
        ):

            st.info(
                "Open 'Enroll Student' from the sidebar."
            )

    with c2:

        if st.button(
            "📷 Start Attendance",
            use_container_width=True,
        ):

            st.info(
                "Open 'Live Attendance' from the sidebar."
            )

    with c3:

        if st.button(
            "📊 View Dashboard",
            use_container_width=True,
        ):

            st.info(
                "Open 'Dashboard' from the sidebar."
            )

    st.markdown(
        '<div class="section-title">System Overview</div>',
        unsafe_allow_html=True,
    )

    a, b, c, d = st.columns(4)

    with a:
        st.markdown(
            """
            <div class="kpi">
                <div class="kpi-icon">👥</div>
                <div class="kpi-title">Students</div>
                <div class="kpi-value">--</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with b:
        st.markdown(
            """
            <div class="kpi">
                <div class="kpi-icon">✅</div>
                <div class="kpi-title">Present Today</div>
                <div class="kpi-value">--</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c:
        st.markdown(
            """
            <div class="kpi">
                <div class="kpi-icon">📈</div>
                <div class="kpi-title">Attendance Rate</div>
                <div class="kpi-value">--%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with d:
        st.markdown(
            """
            <div class="kpi">
                <div class="kpi-icon">🟢</div>
                <div class="kpi-title">System</div>
                <div class="kpi-value">Online</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# =========================================================
# DASHBOARD
# =========================================================

elif page == "📊 Dashboard":

    st.title("📊 Attendance Dashboard")

    st.caption(
        "Real-time overview of your attendance system"
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "👥 Total Students",
            "120",
            "+8"
        )

    with c2:
        st.metric(
            "✅ Present Today",
            "98",
            "+5"
        )

    with c3:
        st.metric(
            "❌ Absent Today",
            "22",
            "-3"
        )

    with c4:
        st.metric(
            "📈 Attendance Rate",
            "81.7%",
            "+2.4%"
        )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Weekly Attendance")

        days = [
            "Mon",
            "Tue",
            "Wed",
            "Thu",
            "Fri",
            "Sat"
        ]

        values = [
            82,
            88,
            79,
            91,
            85,
            76
        ]

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=days,
                y=values,
                mode="lines+markers",
                line=dict(width=3),
                marker=dict(size=8),
            )
        )

        fig.update_layout(
            template="plotly_dark",
            height=350,
            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20
            ),
            yaxis_title="Attendance %",
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        st.subheader("Attendance Distribution")

        fig2 = go.Figure(
            data=[
                go.Pie(
                    labels=[
                        "Present",
                        "Absent",
                        "Late"
                    ],
                    values=[
                        82,
                        13,
                        5
                    ],
                    hole=.55,
                )
            ]
        )

        fig2.update_layout(
            template="plotly_dark",
            height=350,
            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20
            ),
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

# =========================================================
# ENROLL STUDENT
# =========================================================

elif page == "👨‍🎓 Enroll Student":

    st.title("👨‍🎓 Enroll New Student")

    st.caption(
        "Register student details and capture their face"
    )

    col1, col2 = st.columns(2)

    with col1:

        student_id = st.text_input(
            "Student ID",
            placeholder="e.g. 102"
        )

        name = st.text_input(
            "Student Name",
            placeholder="e.g. Amit Kumar"
        )

        email = st.text_input(
            "Email",
            placeholder="student@example.com"
        )

        department = st.selectbox(
            "Department",
            [
                "CSE",
                "CSE - IoT",
                "AIML",
                "ECE",
                "EEE",
                "Mechanical",
                "Civil"
            ]
        )

        year = st.selectbox(
            "Year",
            [
                "1st",
                "2nd",
                "3rd",
                "4th"
            ]
        )

    with col2:

        st.subheader("📸 Face Capture")

        camera = st.camera_input(
            "Capture student's face"
        )

        if camera:

            st.success(
                "Face image captured successfully!"
            )

    if st.button(
        "🚀 Register Student",
        type="primary",
        use_container_width=True,
    ):

        if not student_id or not name:

            st.error(
                "Please enter Student ID and Name."
            )

        elif not camera:

            st.error(
                "Please capture a face image."
            )

        else:

            st.success(
                f"Student {name} is ready for registration."
            )

# =========================================================
# LIVE ATTENDANCE
# =========================================================

elif page == "📷 Live Attendance":

    st.title("📷 Live Face Attendance")

    st.caption(
        "Look at the camera to verify your identity"
    )

    col1, col2 = st.columns(
        [1.5, 1]
    )

    with col1:

        image = st.camera_input(
            "Camera"
        )

        if image:

            st.success(
                "📸 Frame captured. "
                "Send it to the FastAPI recognition endpoint."
            )

    with col2:

        st.subheader("Recognition Result")

        st.info(
            "Waiting for face..."
        )

        st.metric(
            "Confidence",
            "--%"
        )

        st.metric(
            "Status",
            "Waiting"
        )

        if st.button(
            "🔍 Verify Face",
            type="primary",
            use_container_width=True,
        ):

            if image:

                st.success(
                    "Face verification request initiated."
                )

            else:

                st.warning(
                    "Capture an image first."
                )

# =========================================================
# STUDENTS
# =========================================================

elif page == "👥 Students":

    st.title("👥 Student Management")

    st.caption(
        "View and manage registered students"
    )

    search = st.text_input(
        "🔎 Search student",
        placeholder="Search by name or ID..."
    )

    students = [
        {
            "ID": "101",
            "Name": "Rahul Kumar",
            "Department": "CSE",
            "Year": "3rd",
            "Status": "Active",
        },
        {
            "ID": "102",
            "Name": "Amit Kumar",
            "Department": "CSE",
            "Year": "3rd",
            "Status": "Active",
        },
        {
            "ID": "103",
            "Name": "Priya Sharma",
            "Department": "AIML",
            "Year": "2nd",
            "Status": "Active",
        },
    ]

    import pandas as pd

    df = pd.DataFrame(students)

    if search:

        df = df[
            df.astype(str)
            .apply(
                lambda row:
                row.str.contains(
                    search,
                    case=False
                ).any(),
                axis=1
            )
        ]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# ATTENDANCE RECORDS
# =========================================================

elif page == "📋 Attendance Records":

    st.title("📋 Attendance Records")

    st.caption(
        "Browse attendance history"
    )

    import pandas as pd

    data = [
        [
            "102",
            "Amit Kumar",
            "CSE",
            "2026-08-19",
            "09:02 AM",
            "Present"
        ],
        [
            "101",
            "Rahul Kumar",
            "CSE",
            "2026-08-19",
            "09:05 AM",
            "Present"
        ],
        [
            "103",
            "Priya Sharma",
            "AIML",
            "2026-08-19",
            "09:21 AM",
            "Late"
        ],
    ]

    df = pd.DataFrame(
        data,
        columns=[
            "Student ID",
            "Name",
            "Department",
            "Date",
            "Time",
            "Status"
        ]
    )

    status = st.selectbox(
        "Filter Status",
        [
            "All",
            "Present",
            "Absent",
            "Late"
        ]
    )

    if status != "All":

        df = df[
            df["Status"] == status
        ]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download CSV",
        df.to_csv(index=False),
        file_name="attendance.csv",
        mime="text/csv",
        use_container_width=True,
    )

# =========================================================
# REPORTS
# =========================================================

elif page == "📈 Reports":

    st.title("📈 Attendance Reports")

    st.caption(
        "Analyze attendance performance"
    )

    c1, c2 = st.columns(2)

    with c1:

        st.date_input(
            "Start Date"
        )

    with c2:

        st.date_input(
            "End Date"
        )

    st.divider()

    departments = [
        "CSE",
        "CSE - IoT",
        "AIML",
        "ECE"
    ]

    attendance = [
        87,
        82,
        91,
        78
    ]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=departments,
            y=attendance,
            text=[
                f"{x}%"
                for x in attendance
            ],
            textposition="auto",
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=400,
        yaxis_title="Attendance %",
        xaxis_title="Department",
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div style="
        text-align:center;
        padding:35px 0 10px 0;
        color:#64748b;
        font-size:13px;
    ">
        🎯 AI Smart Attendance System
        <br>
        Face Recognition • FastAPI • Streamlit • AI
    </div>
    """,
    unsafe_allow_html=True,
)