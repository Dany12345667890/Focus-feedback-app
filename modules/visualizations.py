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
        plot_bgcolor="#DC0D0D",
        font=dict(color='white'),
        title=dict(font=dict(size=22, color='white'))
    )
    return fig

#=========================
# 1. DAILY FOCUS TREND(LINE CHART)
#=========================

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

    st.plotly_chart(fig, use_container_width=True, key = "Task_breakdwon_plot")




# ==========================
# 3. WEEKLY FOCUS SUMMARY (Bars)
# ==========================

def plot_weekly_focus(df):
    if df.empty:
        st.write("No weekly data yet.")
        return
    
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    df['Week'] = df['Date'].dt.isocalendar().week

    weekly = df.groupby('Week')["Focus_Level"].mean()

    fig = px.bar(
        weekly,
        x = weekly.index,
        y = weekly.values,
        labels={"x": "Week Number", "y": "Average Focus"},
        title="Weekly Focus Summary"
    )
    fig = apply_dark_theme(fig)
    st.plotly_chart(fig, use_container_width=True, key= "weekly_focus_plot")


# =========================
# 4. BEST TIME OF DAY (Scatter 3D
# =========================
def plot_best_time_3d(df):
    if df.empty:
        st.write("No time of day data yet.")
        return
    
    df = df.copy()
    df['Date'] = pd.to_datetime(df['Date'])

    df['Start_Hour'] = pd.to_datetime(df['Start_Time'].astype(str)).dt.hour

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

    st.plotly_chart(fig, use_container_width=True, key= "best_time_plot")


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



