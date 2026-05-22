import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from modules.data_handler import load_data


def safe_to_datetime(series):
    """Convert a series to datetime safely across multiple date formats."""
    if pd.api.types.is_datetime64_any_dtype(series):
        return series
    return pd.to_datetime(series.astype(str), errors="coerce", format="mixed")


# ============================
# TODAY'S METRICS
# ============================
def get_today_metrics(df):
    """Get focus score, sessions, and productive time for today"""
    if df.empty:
        return {
            "focus_score": 0,
            "sessions_today": 0,
            "productive_time": 0,
            "tasks_completed": 0,
            "focus_vs_yesterday": 0,
            "sessions_vs_yesterday": 0
        }
    
    df = df.copy()
    df["Date"] = safe_to_datetime(df["Date"])
    today = pd.Timestamp.now().date()
    yesterday = today - timedelta(days=1)
    
    today_data = df[df["Date"].dt.date == today]
    yesterday_data = df[df["Date"].dt.date == yesterday]
    
    today_focus = round(today_data["Focus_Level"].mean() * 10) if len(today_data) > 0 else 0
    yesterday_focus = round(yesterday_data["Focus_Level"].mean() * 10) if len(yesterday_data) > 0 else 0
    
    focus_change = today_focus - yesterday_focus if yesterday_focus > 0 else 0
    sessions_change = len(today_data) - len(yesterday_data)
    
    return {
        "focus_score": today_focus,
        "sessions_today": len(today_data),
        "productive_time": round(today_data["Duration(mins)"].sum()),
        "tasks_completed": len(today_data.drop_duplicates("Task")),
        "focus_vs_yesterday": focus_change,
        "sessions_vs_yesterday": sessions_change
    }


# ============================
# BASIC STATS
# ============================
def get_basic_stats(df):
    total_sessions = len(df)
    avg_focus = df["Focus_Level"].mean() if total_sessions > 0 else 0
    avg_duration = df["Duration(mins)"].mean() if total_sessions > 0 else 0

    return {
        "total_sessions": total_sessions,
        "avg_focus": round(avg_focus, 2),
        "avg_duration": round(avg_duration, 1)
    }


# ============================
# FOCUS TREND (FOR DASHBOARD CHART)
# ============================
def get_focus_trend(df):
    """Get daily average focus level for line chart (last 7 days)"""
    if df.empty:
        return pd.DataFrame()
    
    df = df.copy()
    df["Date"] = safe_to_datetime(df["Date"])
    
    # Group by date and get average focus
    trend_df = df.groupby("Date")["Focus_Level"].mean().reset_index()
    trend_df = trend_df.sort_values("Date").tail(7)  # Last 7 days
    
    return trend_df


# ============================
# RECENT SESSIONS (FOR DASHBOARD)
# ============================
def get_recent_sessions(df, limit=5):
    """Get last N sessions for recent sessions widget"""
    if df.empty:
        return pd.DataFrame()
    
    df = df.copy()
    df["Date"] = safe_to_datetime(df["Date"])
    
    # Sort by date descending and get last N
    recent = df.sort_values("Date", ascending=False).head(limit)[
        ["Date", "Task", "Start_Time", "Duration(mins)", "Focus_Level"]
    ]
    
    return recent


# ============================
# BEST TIME OF DAY
# ============================
def get_best_time_of_day(df):
    if df.empty:
        return pd.DataFrame()

    df["Start_Time"] = safe_to_datetime(df["Start_Time"])
    df["hour"] = df["Start_Time"].dt.hour

    hourly_trends = df.groupby("hour")["Focus_Level"].mean()
    return hourly_trends


# ============================
# TASK BREAKDOWN
# ============================
def get_task_breakdown(df):
    if df.empty:
        return pd.DataFrame()

    return df["Task"].value_counts()


# ============================
# WEEKLY SUMMARY
# ============================
def get_weekly_summary(df):
    if df.empty:
        return pd.DataFrame()

    df["Date"] = safe_to_datetime(df["Date"])
    df["week"] = df["Date"].dt.isocalendar().week

    weekly = df.groupby("week")["Focus_Level"].agg(["count", "mean"])
    weekly = weekly.rename(columns={"count": "sessions", "mean": "avg_focus"})
    return weekly


# ============================
# MAIN DATA FETCHER
# ============================
def prepare_analysis_data():
    """Central data fetching function - used by both dashboard and analytics"""
    df = load_data()
    return {
        "df": df,
        "today_metrics": get_today_metrics(df),
        "basic_stats": get_basic_stats(df),
        "focus_trend": get_focus_trend(df),
        "recent_sessions": get_recent_sessions(df),
        "best_time": get_best_time_of_day(df),
        "task_counts": get_task_breakdown(df),
        "weekly": get_weekly_summary(df)
    }
                                                                                                                                                                                                                                                     