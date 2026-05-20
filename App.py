import streamlit as st
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
from modules.data_handler import save_entry, load_data
from modules.ai_engine import ai_feedback
from modules.analysis import prepare_analysis_data
from modules.visualizations import render_all_visuals

# Set page title and layout
st.set_page_config(page_title="Ffl 3.0",page_icon="logo.png", layout="wide")

# Title
st.title("🔥 Focus Feedback Loop 3.0")
st.write("Track. Analyze. Improve with AI insights")



tab1, tab2, tab3, tab4 = st.tabs(["📝 Log Session","🕛Live Focus","📊 Analytics","📜 History"])

# ========================
# TAB 1 — LOG SESSION
# ========================

with tab1:
    st.header("📩 Log a Focus Session")

    # Task input
    task = st.text_input("**Task**", placeholder="What are you working on?")

    # -------------------------------
    # SESSION STATE FOR TIMES
    # -------------------------------
    if "start_time" not in st.session_state:
        st.session_state.start_time = datetime.now().time()

    if "end_time" not in st.session_state:
        st.session_state.end_time = (datetime.combine(datetime.today(), st.session_state.start_time)
                                     + timedelta(hours=1)).time()

    # -------------------------------
    # TIME INPUTS (NOW THEY PERSIST)
    # -------------------------------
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

    # Update session state so values remain persistent
    st.session_state.start_time = start_time
    st.session_state.end_time = end_time

    # -------------------------------
    # DURATION CALC
    # -------------------------------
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
    notes = st.text_area("**Notes(Optional)**", placeholder="How did the session go?")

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
                st.info("AI feedback unavailable right now. Your internet is unstable. Your session was saved succesfully")

# ========================
# TAB 2 — LIVE FOCUS TIMER
# ========================
with tab2:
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
# TAB 3 — ANALYTICS
# ========================
with tab3:
    st.header("📊 Analytics Dashboard")
    data = load_data()
    
    if data.empty:
        st.info("No data available yet. Log a session to see analytics.")
    else:
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        total_sessions = len(data)
        total_mins = data["Duration(mins)"].sum()
        avg_focus = data["Focus_Level"].mean()
        best_focus = data["Focus_Level"].max()
        
        with col1:
            st.metric("Total Sessions", int(total_sessions))
        with col2:
            st.metric("Total Focus Time", f"{int(total_mins)} min")
        with col3:
            st.metric("Avg Focus Level", f"{avg_focus:.1f}/10")
        with col4:
            st.metric("Best Session", f"{int(best_focus)}/10")
        
        st.divider()
        
        # Charts
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("📈 Focus Level per Day")
            try:
                chart_data = data.sort_values("Date").copy()
                st.line_chart(chart_data.set_index("Date")["Focus_Level"])
            except Exception as e:
                st.warning(f"Could not render chart: {e}")
        
        with col_chart2:
            st.subheader("Duration vs Focus Level")
            try:
                st.scatter_chart(data["Duration(mins)"])
            except Exception as e:
                st.warning(f"Could not render chart: {e}")
        
        st.divider()
        
        # Two more visualizations
        col_chart3, col_chart4 = st.columns(2)
        
        with col_chart3:
            st.subheader("🎯 Average Focus Level Per Task")
            try:
                task_counts = data["Task"].value_counts()
                st.bar_chart(task_counts)
            except Exception as e:
                st.warning(f"Could not render chart: {e}")
        
        with col_chart4:
            st.subheader("⏰ Best Time of Day")
            try:
                data_time = data.copy()
                data_time["Hour"] = pd.to_datetime(data_time["Start_Time"], format="%H:%M:%S", errors="coerce").dt.hour
                hourly_focus = data_time.groupby("Hour")["Focus_Level"].mean()
                st.bar_chart(hourly_focus)
            except Exception as e:
                st.warning(f"Could not render chart: {e}")

with tab4:
    st.header("📜 Session History")
    df_all = load_data()
    if df_all.empty:
        st.info("No sessions logged yet.")
    else:
        # Show the most recent entries first
        try:
            df_all_sorted = df_all.sort_values(by="Date", ascending=False)
        except Exception:
            df_all_sorted = df_all
        st.dataframe(df_all_sorted, use_container_width=True)