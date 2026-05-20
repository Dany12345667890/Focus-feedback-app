import pandas as pd
import numpy as np
from datetime import datetime
from modules.data_handler import load_data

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
# FOCUS TREND
# ============================
def get_focus_trend(df):
    if df.empty:
        return pd.DataFrame()
    
    df["Date"] = pd.to_datetime(df["Date"])
    trend_df = df.sort_values("Date")[["Date", "Focus_Level"]]
    return trend_df


# ============================
# BEST TIME OF DAY
# ============================
def get_best_time_of_day(df):
    if df.empty:
        return pd.DataFrame()

    df["Start_Time"] = pd.to_datetime(df["Start_Time"])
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

    df["Date"] = pd.to_datetime(df["Date"])
    df["week"] = df["Date"].dt.isocalendar().week

    weekly = df.groupby("week")["Focus_Level"].agg(["count", "mean"])
    weekly = weekly.rename(columns={"count": "sessions", "mean": "avg_focus"})
    return weekly


# ============================
# MAIN DATA FETCHER
# ============================
def prepare_analysis_data():
    df = load_data()
    return {
        "df": df,
        "basic_stats": get_basic_stats(df),
        "trend": get_focus_trend(df),
        "best_time": get_best_time_of_day(df),
        "task_counts": get_task_breakdown(df),
        "weekly": get_weekly_summary(df)
    }
                                                                                                                                                                                                                                                     