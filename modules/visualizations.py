import plotly.express as px
import streamlit as st
import plotly.graph_objects as go
import pandas as pd


#=========================
#GLOBAL DARK THEME SETTINGS
#=========================

def apply_dark_theme(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0e0e0e",
        plot_bgcolor="#252766",
        font=dict(color='white'),
        title=dict(font=dict(size=22, color='white')),
        hovermode="x unified"
    )
    return fig


#=========================
# DASHBOARD - FOCUS SCORE OVER TIME
#=========================
def plot_focus_score_trend(trend_df):
    """Line chart of focus scores over last 7 days for dashboard"""
    if trend_df is None or trend_df.empty:
        st.info("No focus data yet - log a session to see trends")
        return
    
    try:
        # Ensure Date column is datetime
        trend_df = trend_df.copy()
        trend_df["Date"] = pd.to_datetime(trend_df["Date"])
        
        fig = px.line(
            trend_df,
            x="Date",
            y="Focus_Level",
            title="Focus Score Over Time",
            markers=True,
            labels={"Focus_Level": "Average Focus", "Date": "Date"}
        )
        
        fig.update_traces(
            line=dict(color="#00D9FF", width=3),
            marker=dict(size=8, color="#00D9FF")
        )
        
        fig = apply_dark_theme(fig)
        fig.update_layout(height=300)
        
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Could not render focus trend chart: {str(e)}")

def plot_daily_focus(df):
    if df.empty:
        st.write("No task data yet.")
        return
    
    task_counts = df["Task"].value_counts()

    fig = go.Figure(
        go.Pie(
            labels=task_counts.index,
            values=task_counts.values,
            hole=0.3,
            pull=[0.05] * len(task_counts),
        )
    )
    fig.update_traces(textinfo="percent+label")

    fig = apply_dark_theme(fig)
    fig.update_layout(title="Task Breakdown (3D Style)")

    st.plotly_chart(fig, use_container_width=True, key = "Daily_Focus_plot")


# ==========================
# 2 TASK BREAKDOWN (3D Pie Chart)
# ==========================

def plot_task_breakdown(df):
    if df is None or df.empty:
        st.info("No task data yet.")
        return
    
    try:
        task_counts = df["Task"].value_counts()
        
        if len(task_counts) == 0:
            st.info("No task data yet.")
            return

        fig = go.Figure(
            go.Pie(
                labels=task_counts.index,
                values=task_counts.values,
                hole=0.3,
                pull=[0.05] * len(task_counts),
            )
        )
        fig.update_traces(textinfo="percent+label")

        fig = apply_dark_theme(fig)
        fig.update_layout(title="Task Breakdown (3D Style)")

        st.plotly_chart(fig, use_container_width=True, key="Task_breakdown_plot")
    except Exception as e:
        st.error(f"Could not render task breakdown: {str(e)}")




# ==========================
# 3. WEEKLY FOCUS SUMMARY (Bars)
# ==========================

def plot_weekly_focus(df):
    if df is None or df.empty:
        st.info("No weekly data yet.")
        return
    
    try:
        df = df.copy()
        df["Date"] = pd.to_datetime(df["Date"])
        df['Week'] = df['Date'].dt.isocalendar().week

        weekly = df.groupby('Week')["Focus_Level"].mean()
        
        if len(weekly) == 0:
            st.info("No weekly data yet.")
            return

        fig = px.bar(
            x=weekly.index,
            y=weekly.values,
            labels={"x": "Week Number", "y": "Average Focus"},
            title="Weekly Focus Summary"
        )
        fig = apply_dark_theme(fig)
        st.plotly_chart(fig, use_container_width=True, key="weekly_focus_plot")
    except Exception as e:
        st.error(f"Could not render weekly focus chart: {str(e)}")


# =========================
# 4. BEST TIME OF DAY (3D Scatter)
# =========================
def plot_best_time_3d(df):
    if df is None or df.empty:
        st.info("No time of day data yet.")
        return
    
    try:
        df = df.copy()
        df['Date'] = pd.to_datetime(df['Date'])
        df['Start_Time'] = pd.to_datetime(df['Start_Time'], format='%H:%M:%S', errors='coerce')
        df['Start_Hour'] = df['Start_Time'].dt.hour

        # Remove rows with NaT values
        df = df.dropna(subset=['Start_Hour'])
        
        if len(df) == 0:
            st.info("No time of day data yet.")
            return

        fig = px.scatter_3d(
            df,
            x='Start_Hour',
            y='Duration(mins)',
            z='Focus_Level',
            color='Focus_Level',
            title="Best Time of Day for Focus (3D Scatter)",
            labels={"Start_Hour": "Hour of Day"}
        )
        fig = apply_dark_theme(fig)
        st.plotly_chart(fig, use_container_width=True, key="best_time_plot")
    except Exception as e:
        st.error(f"Could not render best time chart: {str(e)}")


# =========================
# MAIN VISUALIZATION DISPATCHER
# =========================
def render_all_visuals(df):
    st.subheader("📈 Daily Focus Trend")
    plot_daily_focus(df)

    st.subheader("🧩 Task Breakdown")
    plot_task_breakdown(df)

    st.subheader("📅 Weekly Focus Summary")
    plot_weekly_focus(df)

    st.subheader("🕛 Best Time of Day (3D Visualization)")
    plot_best_time_3d(df)



