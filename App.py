import streamlit as st
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
from modules.data_handler import save_entry, load_data
from modules.ai_engine import ai_feedback
from modules.analysis import prepare_analysis_data, safe_to_datetime
from modules.visualizations import (
    render_all_visuals, 
    plot_focus_score_trend,
    plot_task_breakdown,
    plot_weekly_focus,
    plot_best_time_3d
)
# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="FFL Dashboard",
    page_icon="logo.png",
    layout="wide"
)

# =========================
# CUSTOM CSS
# =========================

st.markdown("""
<style>

/* MAIN BACKGROUND */
.stApp {
    background-color: #0E1117;
    color: white;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background-color: #111827;
    padding-top: 2rem;
    padding-left: 1rem;
    padding-right: 1rem;
}

/* HEADINGS */
h1, h2, h3, h4 {
    color: white;
}

/* METRIC CARDS */
div[data-testid="metric-container"] {
    background-color: #1C1F26;
    border: 1px solid #2D3748;
    padding: 20px;
    border-radius: 15px;
}

/* BUTTONS */
.stButton>button {
    width: 100%;
    border-radius: 10px;
    height: 3em;
    background-color: #00ADB5;
    color: white;
    border: none;
}

/* RADIO BUTTON TEXT */
.stRadio label {
    color: white !important;
}

/* TEXT */
html, body, [class*="css"] {
    color: white;
}

/* REMOVE TOP SPACE */
.block-container {
    padding-top: 1rem;
}

/* CUSTOM BOX */
.custom-box {
    background-color: #1C1F26;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #2D3748;
}

</style>
""", unsafe_allow_html=True)

# =========================
# HEADER
# =========================

col1, col2 = st.columns([1,5])

with col1:
    st.image("logo.png", width=600)

with col2:
    st.markdown("")
    st.markdown("")
    st.title("Focus Feedback Loop")
    st.caption("Track your focus. Analyze patterns. Improve daily.")

st.markdown("<br>", unsafe_allow_html=True)


# Sidebar Navigation
with st.sidebar:
    st.image("logo.png", width=200)

    st.title("FFL")

    st.caption("Focus Feedback loop")


    st.markdown("---")
    
    page = st.radio(
        "Navigation",
        [
            "📊 Dashboard",
            "📝 Log Session",
            "🕛 Live Timer",
            "📈 Analytics",
            "📜 History"
        ],
        label_visibility="collapsed"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="custom-box">
        <h4>🔥 Current Streak</h4>
        <h2>7 Days</h2>
        <p>Keep pushing.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    dark_mode = st.toggle("Dark Mode", value=True)




# ========================
# PAGE ROUTING
# ========================
if page == "📊 Dashboard":
    st.title("Dashboard")
    st.write("View focus, improve with AI insights")
    
    # Load all data
    analysis_data = prepare_analysis_data()
    today_metrics = analysis_data["today_metrics"]
    
    # Metric cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        focus_change_str = f"{'+' if today_metrics['focus_vs_yesterday'] > 0 else ''}{today_metrics['focus_vs_yesterday']}%"
        st.metric(
            "Focus Score",
            f"{today_metrics['focus_score']}/100",
            focus_change_str if today_metrics['focus_vs_yesterday'] != 0 else "No change"
        )
    
    with col2:
        sessions_change_str = f"{'+' if today_metrics['sessions_vs_yesterday'] > 0 else ''}{today_metrics['sessions_vs_yesterday']}"
        st.metric(
            "Focus Sessions",
            today_metrics['sessions_today'],
            sessions_change_str if today_metrics['sessions_vs_yesterday'] != 0 else "No change"
        )
    
    with col3:
        hours = int(today_metrics['productive_time'] // 60)
        mins = int(today_metrics['productive_time'] % 60)
        st.metric("Productive Time", f"{hours}h {mins}m")
    
    with col4:
        st.metric("Tasks Completed", today_metrics['tasks_completed'])
    
    st.divider()
    
    # Focus trend chart
    col_chart1, col_chart2 = st.columns([2, 1])
    
    with col_chart1:
        st.subheader("Focus Score Over Time")
        try:
            plot_focus_score_trend(analysis_data["focus_trend"])
        except Exception as e:
            st.info("No focus data yet - log a session to see trends")
    
    with col_chart2:
        st.subheader("Today's Summary")
        recent = analysis_data["recent_sessions"]
        if not recent.empty and len(recent) > 0:
            st.write("#### Recent Sessions")
            try:
                for idx, row in recent.head(3).iterrows():
                    time_str = str(row['Start_Time'])[:5] if pd.notna(row['Start_Time']) else "N/A"
                    duration_str = f"{int(row['Duration(mins)'])}" if pd.notna(row['Duration(mins)']) else "0"
                    focus_level = int(row['Focus_Level']) if pd.notna(row['Focus_Level']) else 0
                    st.write(f"**{row['Task']}**")
                    st.caption(f"{time_str} • {duration_str}min • {focus_level}/10")
            except Exception as e:
                st.info("No sessions today yet")
        else:
            st.info("No sessions today yet")
    
    st.divider()
elif page == "📝 Log Session":
    st.header("📩 Log a Focus Session")

    # Task input
    task = st.text_input("**Task**", placeholder="What are you working on?")

    # Session state for persistent times
    if "start_time" not in st.session_state:
        st.session_state.start_time = datetime.now().time()

    if "end_time" not in st.session_state:
        st.session_state.end_time = (datetime.combine(datetime.today(), st.session_state.start_time)
                                     + timedelta(hours=1)).time()

    col1, col2 = st.columns(2)

    with col1:
        start_time = st.time_input(
            "Start Time",
            value=st.session_state.start_time,
            key="start_time_input"
        )

    with col2:
        end_time = st.time_input(
            "End Time",
            value=st.session_state.end_time,
            key="end_time_input"
        )

    st.session_state.start_time = start_time
    st.session_state.end_time = end_time

    # Duration calculation
    start_dt = datetime.combine(datetime.today(), start_time)
    end_dt = datetime.combine(datetime.today(), end_time)
    duration = (end_dt - start_dt).total_seconds() / 60

    if duration < 0:
        duration = 0
        st.warning("End time is earlier than start time. Duration has been set to 0.")

    st.write(f"**Duration**: {duration:.1f} mins")

    # Focus slider
    focus_level = st.slider("**Focus Level (1-10)**", 1, 10)

    # Notes
    notes = st.text_area("**Notes (Optional)**", placeholder="How did the session go?")

    # Save entry
    if st.button("Save Entry"):
        if task.strip() == "":
            st.error("Task cannot be empty.")
        else:
            save_entry(task, start_time, end_time, duration, focus_level, notes)
            st.success("Entry Saved!")

            # AI Insight
            try:
                feedback = ai_feedback(task, focus_level, notes)
                st.subheader("🤖 AI Feedback")
                st.write(feedback)
            except Exception as e:
                st.info("AI feedback unavailable right now. Your internet may be unstable. Your session was saved successfully")

# ========================
# TAB 2 — LIVE FOCUS TIMER
# ========================
elif page == "🕛 Live Timer":
    st.header("⏱️ Live Focus Timer")
    
    # Initialize session state for timer
    if "timer_running" not in st.session_state:
        st.session_state.timer_running = False
    if "timer_seconds" not in st.session_state:
        st.session_state.timer_seconds = 0
    if "timer_total" not in st.session_state:
        st.session_state.timer_total = 1500  # 25 min default
    if "timer_task" not in st.session_state:
        st.session_state.timer_task = ""
    if "timer_start_time" not in st.session_state:
        st.session_state.timer_start_time = None
    
    # Timer setup
    col_setup1, col_setup2 = st.columns(2)
    
    with col_setup1:
        st.session_state.timer_task = st.text_input(
            "Task for this session",
            value=st.session_state.timer_task,
            placeholder="What will you focus on?"
        )
    
    with col_setup2:
        minutes = st.number_input("Duration (minutes)", min_value=1, max_value=120, value=25)
        st.session_state.timer_total = minutes * 60
    
    st.divider()
    
    # Calculate timer display values
    remaining = st.session_state.timer_total - st.session_state.timer_seconds
    mins, secs = divmod(remaining, 60)
    progress_percent = ((st.session_state.timer_total - remaining) / st.session_state.timer_total) * 100 if st.session_state.timer_total > 0 else 0
    
    # Display circular timer using SVG
    st.markdown(f"""
    <div style="display: flex; justify-content: center; align-items: center; height: 400px;">
        <div style="position: relative; width: 300px; height: 300px;">
            <svg width="300" height="300" style="position: absolute; top: 0; left: 0;">
                <!-- Gray circle base -->
                <circle cx="150" cy="150" r="140" fill="none" stroke="#e0e0e0" stroke-width="20"/>
                <!-- Green progress circle -->
                <circle cx="150" cy="150" r="140" fill="none" stroke="#00aa00" stroke-width="20"
                        stroke-dasharray="{progress_percent * 8.8:.1f}, 880" stroke-linecap="round"
                        style="transform: rotate(-90deg); transform-origin: 150px 150px;"/>
            </svg>
            <!-- Timer text -->
            <div style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); text-align: center;">
                <div style="font-size: 80px; font-weight: bold; color: #00aa00; font-family: monospace;">
                    {int(mins):02d}:{int(secs):02d}
                </div>
                <div style="font-size: 18px; color: #666; margin-top: 10px;">
                    {progress_percent:.0f}% Complete
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    # Timer controls
    col_controls1, col_controls2, col_controls3 = st.columns(3)
    
    with col_controls1:
        if st.button("▶️ Start", use_container_width=True):
            st.session_state.timer_running = True
            if st.session_state.timer_start_time is None:
                st.session_state.timer_start_time = datetime.now()
            st.rerun()
    
    with col_controls2:
        if st.button("⏸️ Pause", use_container_width=True):
            st.session_state.timer_running = False
            st.rerun()
    
    with col_controls3:
        if st.button("⏹️ Stop & Save", use_container_width=True):
            if st.session_state.timer_task.strip() == "":
                st.error("Please enter a task name!")
            else:
                # Calculate actual duration
                actual_duration = st.session_state.timer_total - st.session_state.timer_seconds
                actual_duration_mins = actual_duration / 60
                
                # Check if session is incomplete
                is_incomplete = st.session_state.timer_seconds < st.session_state.timer_total
                
                if is_incomplete:
                    # Show incomplete session confirmation
                    st.warning(f"⏱️ **Session Incomplete** - You completed {actual_duration_mins:.0f} of {minutes} minutes")
                    
                    col_confirm1, col_confirm2 = st.columns(2)
                    
                    with col_confirm1:
                        if st.button("✅ Save Anyway", use_container_width=True):
                            # Ask user to rate focus level for incomplete session
                            st.session_state.show_focus_rating = True
                    
                    with col_confirm2:
                        if st.button("⏱️ Keep Going", use_container_width=True):
                            st.session_state.timer_running = True
                            st.rerun()
                    
                    # Show focus rating if user chose to save
                    if st.session_state.get("show_focus_rating", False):
                        st.info("How focused were you during this session?")
                        focus_level = st.slider("**Rate Your Focus Level**", 1, 10, 5, key="incomplete_focus_rating")
                        
                        if st.button("Confirm & Save", use_container_width=True):
                            # Save entry
                            start_time = (datetime.now() - timedelta(seconds=actual_duration)).time()
                            end_time = datetime.now().time()
                            
                            save_entry(
                                task=st.session_state.timer_task,
                                start_time=start_time,
                                end_time=end_time,
                                duration=actual_duration_mins,
                                focus_level=focus_level,
                                notes=f"Incomplete timer session (stopped after {actual_duration_mins:.0f}/{minutes} min)"
                            )
                            
                            st.success(f"✅ Session saved! ({actual_duration_mins:.0f} min, Focus: {focus_level}/10)") 
                            
                            # Reset timer
                            st.session_state.timer_running = False
                            st.session_state.timer_seconds = 0
                            st.session_state.timer_task = ""
                            st.session_state.timer_start_time = None
                            st.session_state.show_focus_rating = False
                            st.rerun()
                
                else:
                    # Session completed successfully
                    focus_level = 10  # Full completion = excellent focus
                    
                    # Save entry
                    start_time = (datetime.now() - timedelta(seconds=actual_duration)).time()
                    end_time = datetime.now().time()
                    
                    save_entry(
                        task=st.session_state.timer_task,
                        start_time=start_time,
                        end_time=end_time,
                        duration=actual_duration_mins,
                        focus_level=focus_level,
                        notes="Timer-based session (completed)"
                    )
                    
                    st.success(f"🎉 **Session Completed!** Excellent focus - {actual_duration_mins:.0f} min") 
                    
                    # Reset timer
                    st.session_state.timer_running = False
                    st.session_state.timer_seconds = 0
                    st.session_state.timer_task = ""
                    st.session_state.timer_start_time = None
                    st.rerun()
    
    # Run timer loop
    if st.session_state.timer_running:
        st.session_state.timer_seconds += 1
        
        if st.session_state.timer_seconds >= st.session_state.timer_total:
            st.session_state.timer_running = False
            st.session_state.timer_seconds = 0
            st.balloons()
            st.success("🎉 Time's up! Great focus session!")
        
        import time
        time.sleep(1)
        st.rerun()

# ========================
# PAGE 4 — ANALYTICS
# ========================
elif page == "📈 Analytics":
    st.header("📊 Analytics Dashboard")
    
    analysis_data = prepare_analysis_data()
    data = analysis_data["df"]
    basic_stats = analysis_data["basic_stats"]
    
    if data.empty:
        st.info("No data available yet. Log a session to see analytics.")
    else:
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Sessions", int(basic_stats["total_sessions"]))
        with col2:
            total_mins = int(data["Duration(mins)"].sum())
            st.metric("Total Focus Time", f"{total_mins} min")
        with col3:
            st.metric("Avg Focus Level", f"{basic_stats['avg_focus']:.1f}/10")
        with col4:
            best_focus = int(data["Focus_Level"].max())
            st.metric("Best Session", f"{best_focus}/10")
        
        st.divider()
        
        # Charts - DELEGATED TO VISUALIZATION MODULE
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("📈 Focus Trend")
            plot_focus_score_trend(analysis_data["focus_trend"])
        
        with col_chart2:
            st.subheader("🧩 Task Breakdown")
            plot_task_breakdown(data)
        
        st.divider()
        
        col_chart3, col_chart4 = st.columns(2)
        
        with col_chart3:
            st.subheader("📅 Weekly Summary")
            plot_weekly_focus(data)
        
        with col_chart4:
            st.subheader("🕛 Best Time of Day")
            plot_best_time_3d(data)

# ========================
# PAGE 5 — SESSION HISTORY
# ========================
elif page == "📜 History":
    st.header("📜 Session History")
    data = load_data()
    
    if data.empty:
        st.info("No sessions logged yet.")
    else:
        # Sort by date descending (most recent first)
        data_sorted = data.copy()
        data_sorted["Date"] = safe_to_datetime(data_sorted["Date"])
        data_sorted = data_sorted.sort_values(by="Date", ascending=False)
        
        st.dataframe(data_sorted, use_container_width=True)