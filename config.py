import os

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "inputs")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

# Input files
FILES = {
    "sales": os.path.join(INPUT_DIR, "AI_Assignment_Input_1_Sales_SANITIZED.xlsx"),
    "construction": os.path.join(INPUT_DIR, "AI_Assignment_Input_2_Construction_Tracking.xlsx"),
    "collections": os.path.join(INPUT_DIR, "AI_Assignment_Input_3_Collections_Tracker.xlsx"),
    "targets": os.path.join(INPUT_DIR, "AI_Assignment_Input_4_AOP_Targets.xlsx"),
}

# Period
PERIOD = {
    "months": [46113, 46143, 46174],
    "labels": {46113: "Apr-26", 46143: "May-26", 46174: "Jun-26"},
    "quarter": "Q1 FY27"
}

# Business rules thresholds
RULES = {
    "sales_risk_threshold": 0.80,
    "collections_risk_threshold": 0.85,
    "overdue_days_threshold": 30,
    "construction_delay_threshold": 15,
    "cost_overrun_threshold": 0.10,
}

# Ollama config
OLLAMA = {
    "url": "http://localhost:11434/api/generate",
    "model": "mistral"
}