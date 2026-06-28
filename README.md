# Godrej AI Site Performance & Cash Flow Agent

## Overview
An AI-powered agentic pipeline that automates month-end site performance and cash flow review for a real estate leadership team. Reads 4 input Excel files, applies business rules deterministically, uses a local LLM (Mistral via Ollama) for AI synthesis, and generates a 7-sheet leadership-ready Excel report.

## Tools & Stack
- Python 3.14
- pandas, openpyxl — data ingestion and Excel output
- Ollama + Mistral 7B (local, free) — AI summaries and draft communications
- Rule-based engine — all calculations handled deterministically

## Folder Structure
godrej_ai_agent/

├── inputs/          # Place all 4 Excel input files here

├── outputs/         # Generated report appears here

├── agents/

│   ├── ingestion_agent.py   # Reads all 4 Excel files

│   ├── rules_engine.py      # Business rules engine

│   ├── ai_agent.py          # Mistral LLM integration

│   └── report_generator.py  # Excel report generation

├── utils/

│   └── helpers.py           # Utility functions

├── config.py        # Paths, thresholds, settings

├── main.py          # Entry point

└── requirements.txt

## Setup & Run

### 1. Install Ollama
Download from https://ollama.com and run:
```bash
ollama pull mistral
```

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3. Place input files in inputs/ folder
- AI_Assignment_Input_1_Sales_SANITIZED.xlsx
- AI_Assignment_Input_2_Construction_Tracking.xlsx
- AI_Assignment_Input_3_Collections_Tracker.xlsx
- AI_Assignment_Input_4_AOP_Targets.xlsx

### 4. Run the agent
```bash
python main.py
```

### 5. Output
Report generated at: `outputs/Godrej_Q1_FY27_Performance_Report.xlsx`

## Business Rules Applied
| Area | Rule |
|------|------|
| Sales | Flag RED if booking value < 80% of AOP target |
| Sales | Compare actual 1BHK/2BHK/3BHK mix vs targets |
| Collections | Flag if collections < 85% of target |
| Collections | Mark HIGH risk if overdue > 30 days |
| Construction | Flag HIGH if delay > 15 days |
| Construction | Flag if delay reason missing |
| Cost | Flag if actual cost > planned cost by > 10% |
| Data Quality | Flag missing owners, SAP codes, dates, mismatches |
| Cross-file | Flag project/tower mapping gaps across files |

## Output Sheets
1. **Summary Dashboard** — Q1 targets + RAG risk summary
2. **Sales Performance** — vs AOP with product mix
3. **Collections Risk** — customer-level risk flags
4. **Construction Risk** — delay and cost overrun flags
5. **Data Quality Issues** — missing/conflicting data
6. **Owner Action Plan** — who does what by when
7. **Draft Communications** — AI-written emails and messages

## Assumptions
- Sales data (Aster Grove Residences) does not directly map to AOP project names — flagged as cross-file data quality issue
- Construction towers T4-T7 do not map to AOP targets — flagged similarly
- Actuals distributed proportionally across projects pending master mapping table

## Limitations
- Ollama/Mistral runs locally — AI sections take 3-5 minutes
- Project-level sales vs target comparison requires a master project mapping file not provided in inputs
- Collections targets from AOP not yet linked to actuals (requires project mapping)

## AI Usage
AI (Mistral 7B via Ollama) is used only for:
- Escalation summary narrative
- Month-end leadership summary
- Draft email and Teams message generation

All calculations, flags, and risk ratings are handled deterministically by the rules engine.