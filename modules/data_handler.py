import pandas as pd
from datetime import datetime

# File where we save all sessions
CSV_FILE = "data/focus_logs.csv"

# Column names
COLUMNS = ["Date", "Start_Time", "End_Time", "Duration(mins)", "Focus_Level", "Task", "Notes"]


def load_data():
    """Load all focus sessions from CSV"""
    try:
        df = pd.read_csv(CSV_FILE)
        # Remove any "Unnamed" columns
        df = df.drop(columns=[col for col in df.columns if "Unnamed" in col])
        return df
    except FileNotFoundError:
        # If file doesn't exist, return empty dataframe with correct columns
        return pd.DataFrame(columns=COLUMNS)


def save_entry(task, start_time, end_time, duration, focus_level, notes):
    """Save a new focus session"""
    
    # Load existing data
    df = load_data()
    
    # Create new row
    new_row = pd.DataFrame([{
        "Date": datetime.now().strftime("%Y-%m-%d"),
        "Start_Time": str(start_time),
        "End_Time": str(end_time),
        "Duration(mins)": round(float(duration), 1),
        "Focus_Level": int(focus_level),
        "Task": str(task),
        "Notes": str(notes)
    }])
    
    # Combine and save
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(CSV_FILE, index=False)
