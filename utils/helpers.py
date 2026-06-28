import pandas as pd
from datetime import datetime

def excel_date_to_str(excel_date):
    """Convert Excel serial date number to readable string."""
    try:
        if pd.isna(excel_date):
            return None
        if isinstance(excel_date, (int, float)):
            dt = pd.Timestamp('1899-12-30') + pd.Timedelta(days=int(excel_date))
            return dt.strftime('%d-%b-%Y')
        return str(excel_date)
    except:
        return None

def excel_date_to_month(excel_date):
    """Convert Excel serial date to month serial (first day of month)."""
    try:
        if pd.isna(excel_date):
            return None
        if isinstance(excel_date, (int, float)):
            dt = pd.Timestamp('1899-12-30') + pd.Timedelta(days=int(excel_date))
            first_of_month = dt.replace(day=1)
            delta = first_of_month - pd.Timestamp('1899-12-30')
            return delta.days
        return None
    except:
        return None

def safe_divide(numerator, denominator):
    """Safe division returning 0 if denominator is 0."""
    try:
        if denominator == 0 or pd.isna(denominator):
            return 0
        return numerator / denominator
    except:
        return 0

def format_crore(value):
    """Format number as INR Crore string."""
    try:
        return f"₹{value:.2f} Cr"
    except:
        return "₹0.00 Cr"

def pct(value, total):
    """Return percentage string."""
    try:
        p = (value / total) * 100
        return f"{p:.1f}%"
    except:
        return "0.0%"

def flag_status(actual, target, threshold):
    """Return RAG status based on achievement vs threshold."""
    try:
        ratio = actual / target
        if ratio >= 1.0:
            return "GREEN"
        elif ratio >= threshold:
            return "AMBER"
        else:
            return "RED"
    except:
        return "RED"

def log(message):
    """Simple console logger with timestamp."""
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {message}")