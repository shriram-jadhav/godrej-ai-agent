import requests
import json
from config import OLLAMA
from utils.helpers import log

def query_mistral(prompt):
    """Send prompt to local Mistral via Ollama and return response."""
    try:
        response = requests.post(
            OLLAMA["url"],
            json={
                "model": OLLAMA["model"],
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )
        result = response.json()
        return result.get("response", "").strip()
    except Exception as e:
        log(f"Ollama error: {e}")
        return "AI response unavailable - please review manually."


def generate_escalation_summary(sales_flags, collections_flags, construction_flags):
    log("Generating AI Escalation Summary...")
    red_sales = sales_flags[sales_flags["Status"] == "RED"]
    high_collections = collections_flags[collections_flags["Risk"] == "HIGH"]
    high_construction = construction_flags[construction_flags["Risk"] == "HIGH"]

    prompt = f"""
You are a real estate business analyst preparing a leadership escalation summary.

Based on the following data for Q1 FY27, write a concise escalation summary (max 200 words) 
highlighting top risks and recommended actions.

RED Sales Projects ({len(red_sales)} items):
{red_sales[["Project","Month","Achievement %","Sales Head"]].to_string(index=False) if len(red_sales) > 0 else "None"}

HIGH Risk Collections ({len(high_collections)} items):
{high_collections[["Project","Customer","Days Overdue","Outstanding (INR)"]].head(5).to_string(index=False) if len(high_collections) > 0 else "None"}

HIGH Risk Construction ({len(high_construction)} items):
{high_construction[["Tower","Activity","Delay Days","Flags"]].head(5).to_string(index=False) if len(high_construction) > 0 else "None"}

Write the escalation summary for leadership review:
"""
    return query_mistral(prompt)


def generate_draft_communications(sales_flags, collections_flags):
    log("Generating Draft Communications...")
    comms = {}

    # Sales communication
    red_projects = sales_flags[sales_flags["Status"] == "RED"]
    if len(red_projects) > 0:
        project_list = red_projects[["Project","Month","Achievement %","Sales Head"]].to_string(index=False)
        prompt = f"""
Write a professional email from the Business Head to the Sales Heads regarding underperformance.

Underperforming projects:
{project_list}

Keep it firm but constructive. Ask for recovery plan by next week. Max 150 words.
Subject line included.
"""
        comms["sales_email"] = query_mistral(prompt)

    # Collections communication
    high_risk = collections_flags[collections_flags["Risk"] == "HIGH"].head(5)
    if len(high_risk) > 0:
        cust_list = high_risk[["Customer","Days Overdue","Outstanding (INR)","Collections Owner"]].to_string(index=False)
        prompt = f"""
Write a professional internal message to the Collections team regarding high-risk overdue accounts.

High risk accounts:
{cust_list}

Ask for immediate follow-up and status update by end of week. Max 120 words.
"""
        comms["collections_message"] = query_mistral(prompt)

    return comms


def generate_month_end_summary(sales_flags, collections_flags, construction_flags, targets):
    log("Generating Month-End Summary...")
    try:
        total_sales_target = targets["Booking Value Target"].sum()
        total_collections_target = targets["Collections Target"].sum()
    except:
        total_sales_target = 224
        total_collections_target = 176

    green_sales = len(sales_flags[sales_flags["Status"] == "GREEN"])
    red_sales = len(sales_flags[sales_flags["Status"] == "RED"])
    high_risk_col = len(collections_flags[collections_flags["Risk"] == "HIGH"])
    high_risk_con = len(construction_flags[construction_flags["Risk"] == "HIGH"])

    prompt = f"""
You are preparing a month-end CBE (Cost-Budget-Estimate) style leadership report for Q1 FY27 
for a real estate company (Godrej Properties style).

Key metrics:
- Q1 Sales Target: ₹{total_sales_target} Cr
- Q1 Collections Target: ₹{total_collections_target} Cr
- Sales GREEN projects: {green_sales}
- Sales RED projects: {red_sales}
- High risk collection accounts: {high_risk_col}
- High risk construction activities: {high_risk_con}

Write a 3-paragraph leadership summary:
1. Overall Q1 performance snapshot
2. Key risks and escalations
3. Recommended immediate actions

Keep it professional, concise and leadership-ready. Max 250 words.
"""
    return query_mistral(prompt)


def run_ai_agent(results, targets_summary):
    log("=== Running AI Agent ===")
    ai_outputs = {
        "escalation_summary": generate_escalation_summary(
            results["sales_flags"],
            results["collections_flags"],
            results["construction_flags"]
        ),
        "draft_communications": generate_draft_communications(
            results["sales_flags"],
            results["collections_flags"]
        ),
        "month_end_summary": generate_month_end_summary(
            results["sales_flags"],
            results["collections_flags"],
            results["construction_flags"],
            targets_summary
        )
    }
    log("=== AI Agent Complete ===")
    return ai_outputs