from agents.ingestion_agent import load_all
from agents.rules_engine import run_all_rules
from agents.ai_agent import run_ai_agent
from agents.report_generator import generate_excel_report
from utils.helpers import log
import os

def main():
    log("╔══════════════════════════════════════════════╗")
    log("║   GODREJ AI SITE PERFORMANCE AGENT - Q1 FY27 ║")
    log("╚══════════════════════════════════════════════╝")

    # Step 1: Load all data
    data = load_all()

    # Step 2: Run rules engine
    results = run_all_rules(data)

    # Step 3: Run AI agent (Mistral via Ollama)
    ai_outputs = run_ai_agent(results, data["targets"]["summary"])

    # Step 4: Generate Excel report
    output_path = generate_excel_report(results, ai_outputs, data["targets"])

    log("╔══════════════════════════════════════════════╗")
    log("║   PIPELINE COMPLETE - CHECK OUTPUTS FOLDER   ║")
    log("╚══════════════════════════════════════════════╝")
    log(f"Report saved at: {output_path}")

if __name__ == "__main__":
    main()