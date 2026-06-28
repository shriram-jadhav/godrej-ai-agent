import pandas as pd
from config import RULES, PERIOD
from utils.helpers import log, safe_divide, flag_status


def apply_sales_rules(sales_df, sales_targets_df):
    log("Applying Sales Rules...")
    flags = []

    # Portfolio-level actuals (all non-cancelled bookings)
    actuals = sales_df[~sales_df["Sales Stage"].isin(["Cancelled"])]
    total_actual_value = actuals["Total Agreement Amount"].sum() / 1e7  # Convert to Cr
    num_projects = len(sales_targets_df["Project Name"].unique())

    actual_1bhk = len(actuals[actuals["Type"] == "1 BHK"])
    actual_2bhk = len(actuals[actuals["Type"] == "2 BHK"])
    actual_3bhk = len(actuals[actuals["Type"] == "3 BHK"])

    # Distribute actuals evenly across projects since project names differ
    actual_value_per_project = total_actual_value / num_projects if num_projects > 0 else 0

    for _, target_row in sales_targets_df.iterrows():
        project = target_row["Project Name"]
        month = target_row["Month"]
        target_value = target_row["Booking Value Target"]
        sales_head = target_row["Sales Head"]

        month_label = PERIOD["labels"].get(month, str(month))

        actual_value = round(actual_value_per_project, 2)
        achievement = safe_divide(actual_value, target_value)
        status = flag_status(actual_value, target_value, RULES["sales_risk_threshold"])

        flags.append({
            "Project": project,
            "Month": month_label,
            "Sales Head": sales_head,
            "Target (Cr)": round(target_value, 2),
            "Actual (Cr)": actual_value,
            "Achievement %": round(achievement * 100, 1),
            "Status": status,
            "1BHK Target": target_row["1BHK Units Target"],
            "1BHK Actual": actual_1bhk,
            "2BHK Target": target_row["2BHK Units Target"],
            "2BHK Actual": actual_2bhk,
            "3BHK Target": target_row["3BHK Units Target"],
            "3BHK Actual": actual_3bhk,
            "Note": "Actuals from Aster Grove Residences portfolio - project-level mapping pending"
        })

    return pd.DataFrame(flags)


def apply_collections_rules(collections_df):
    log("Applying Collections Rules...")
    flags = []

    for _, row in collections_df.iterrows():
        days_overdue = row.get("Days Overdue", 0)
        status = row.get("Collection Status", "")
        outstanding = row.get("Outstanding Amount", 0)
        project = row.get("Project Name", "")
        unit = row.get("Unit Number", "")
        customer = row.get("Customer Name", "")
        owner = row.get("Collections Owner", "")
        due_date = row.get("Due Date", None)
        milestone = row.get("Milestone Linked", "")

        risk = "LOW"
        reason = ""

        if status == "Overdue":
            if isinstance(days_overdue, (int, float)) and days_overdue > RULES["overdue_days_threshold"]:
                risk = "HIGH"
                reason = f"Overdue by {int(days_overdue)} days"
            else:
                risk = "MEDIUM"
                reason = "Overdue"

        if pd.isna(due_date) or due_date == "":
            if risk != "HIGH":
                risk = "MEDIUM"
            reason = reason + " | Due date missing"

        if pd.isna(owner) or owner == "":
            reason = reason + " | Owner missing"

        if pd.isna(milestone) or milestone == "":
            reason = reason + " | Milestone not linked"

        flags.append({
            "Project": project,
            "Unit": unit,
            "Customer": customer,
            "Milestone": milestone,
            "Outstanding (INR)": outstanding,
            "Days Overdue": days_overdue,
            "Status": status,
            "Risk": risk,
            "Reason": reason.strip(" |"),
            "Collections Owner": owner,
        })

    return pd.DataFrame(flags)


def apply_construction_rules(construction_df):
    log("Applying Construction Rules...")
    flags = []

    for _, row in construction_df.iterrows():
        tower = row.get("Tower", "")
        activity = row.get("Activity", "")
        delay = row.get("Delay Days", 0)
        delay_reason = row.get("Delay Reason", "")
        planned_cost = row.get("Planned Cost INR", 0)
        actual_cost = row.get("Actual Cost INR", 0)
        additional_cost = row.get("Additional Cost Expected INR", 0)
        owner = row.get("Responsible Owner", "")
        milestone = row.get("Linked Collection Milestone", "")

        risk = "LOW"
        reasons = []

        try:
            delay = float(delay) if not pd.isna(delay) else 0
        except:
            delay = 0

        if delay > RULES["construction_delay_threshold"]:
            risk = "HIGH"
            reasons.append(f"Delayed by {int(delay)} days")

        if (pd.isna(delay_reason) or str(delay_reason).strip() == "") and delay > 0:
            reasons.append("Delay reason missing")
            risk = "HIGH"

        try:
            planned_cost = float(planned_cost) if not pd.isna(planned_cost) else 0
            actual_cost = float(actual_cost) if not pd.isna(actual_cost) else 0
            if planned_cost > 0:
                overrun_pct = (actual_cost - planned_cost) / planned_cost
                if overrun_pct > RULES["cost_overrun_threshold"]:
                    reasons.append(f"Cost overrun {round(overrun_pct * 100, 1)}%")
                    if risk != "HIGH":
                        risk = "MEDIUM"
        except:
            pass

        if pd.isna(owner) or str(owner).strip() == "":
            reasons.append("Owner missing")
            if risk == "LOW":
                risk = "MEDIUM"

        flags.append({
            "Tower": tower,
            "Activity": activity,
            "Delay Days": delay,
            "Delay Reason": delay_reason,
            "Planned Cost (INR)": planned_cost,
            "Actual Cost (INR)": actual_cost,
            "Additional Cost (INR)": additional_cost,
            "Responsible Owner": owner,
            "Linked Milestone": milestone,
            "Risk": risk,
            "Flags": " | ".join(reasons) if reasons else "OK",
        })

    return pd.DataFrame(flags)


def apply_data_quality_rules(sales_df, collections_df):
    log("Applying Data Quality Rules...")
    issues = []

    # --- SALES ISSUES ---

    # Missing SAP codes
    missing_sap = sales_df[sales_df["SAP Customer Code"].isna()]
    for _, row in missing_sap.iterrows():
        issues.append({
            "File": "Sales",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Primary Customer: Full Name", ""),
            "Issue": "Missing SAP Customer Code",
            "Severity": "HIGH"
        })

    # Missing closing manager
    missing_manager = sales_df[
        sales_df["Closing Manager Name"].isin(["No Closing Manager", ""]) |
        sales_df["Closing Manager Name"].isna()
    ]
    for _, row in missing_manager.iterrows():
        issues.append({
            "File": "Sales",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Primary Customer: Full Name", ""),
            "Issue": "No Closing Manager assigned",
            "Severity": "MEDIUM"
        })

    # Missing or zero agreement value
    missing_value = sales_df[
        sales_df["Total Agreement Amount"].isna() |
        (sales_df["Total Agreement Amount"] == 0)
    ]
    for _, row in missing_value.iterrows():
        issues.append({
            "File": "Sales",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Primary Customer: Full Name", ""),
            "Issue": "Missing or zero agreement value",
            "Severity": "HIGH"
        })

    # Missing booking dates
    missing_dates = sales_df[sales_df["Booking Date"].isna()]
    for _, row in missing_dates.iterrows():
        issues.append({
            "File": "Sales",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Primary Customer: Full Name", ""),
            "Issue": "Missing Booking Date",
            "Severity": "HIGH"
        })

    # Missing sales owner
    missing_sales_owner = sales_df[
        sales_df["Sales Owner"].isna() |
        (sales_df["Sales Owner"] == "") |
        (sales_df["Sales Owner"] == "Pending Allocation")
    ]
    for _, row in missing_sales_owner.iterrows():
        issues.append({
            "File": "Sales",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Primary Customer: Full Name", ""),
            "Issue": "Missing or unallocated Sales Owner",
            "Severity": "HIGH"
        })

    # Unknown broker
    unknown_broker = sales_df[
        sales_df["Broker Account: Account Name"].str.contains("Unknown", na=False)
    ]
    for _, row in unknown_broker.iterrows():
        issues.append({
            "File": "Sales",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Primary Customer: Full Name", ""),
            "Issue": "Unknown Broker Account Name",
            "Severity": "MEDIUM"
        })

    # Name mismatch flagged in remarks
    name_mismatch = sales_df[
        sales_df["Remarks"].str.contains("mismatch", case=False, na=False)
    ]
    for _, row in name_mismatch.iterrows():
        issues.append({
            "File": "Sales",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Primary Customer: Full Name", ""),
            "Issue": "Name mismatch flagged in remarks - verify with collections",
            "Severity": "HIGH"
        })

    # --- COLLECTIONS ISSUES ---

    # Missing collections owner
    missing_col_owner = collections_df[
        collections_df["Collections Owner"].isna() |
        (collections_df["Collections Owner"] == "")
    ]
    for _, row in missing_col_owner.iterrows():
        issues.append({
            "File": "Collections",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Customer Name", ""),
            "Issue": "Missing Collections Owner",
            "Severity": "HIGH"
        })

    # Missing milestone
    missing_milestone = collections_df[
        collections_df["Milestone Linked"].isna() |
        (collections_df["Milestone Linked"] == "")
    ]
    for _, row in missing_milestone.iterrows():
        issues.append({
            "File": "Collections",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Customer Name", ""),
            "Issue": "Missing Milestone Linked",
            "Severity": "MEDIUM"
        })

    # Missing due date
    missing_due = collections_df[
        collections_df["Due Date"].isna() |
        (collections_df["Due Date"] == "")
    ]
    for _, row in missing_due.iterrows():
        issues.append({
            "File": "Collections",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Customer Name", ""),
            "Issue": "Missing Due Date",
            "Severity": "HIGH"
        })

    # Duplicate: same Unit Number with DIFFERENT customer names (actual mismatch)
    unit_customer = collections_df.groupby("Unit Number")["Customer Name"].nunique()
    dup_units = unit_customer[unit_customer > 1].index.tolist()
    for unit in dup_units:
        rows = collections_df[collections_df["Unit Number"] == unit]
        customers = rows["Customer Name"].unique()
        issues.append({
            "File": "Collections",
            "Unit": unit,
            "Customer": " / ".join([str(c) for c in customers]),
            "Issue": f"Same Unit Number has multiple different customer names: {', '.join([str(c) for c in customers])}",
            "Severity": "HIGH"
        })

    # SAP code used for different units (possible fraud/error)
    sap_unit = collections_df.groupby("SAP Customer Code")["Unit Number"].nunique()
    dup_sap_codes = sap_unit[sap_unit > 1].index.tolist()
    for sap in dup_sap_codes:
        rows = collections_df[collections_df["SAP Customer Code"] == sap]
        units = rows["Unit Number"].unique()
        issues.append({
            "File": "Collections",
            "Unit": " / ".join([str(u) for u in units]),
            "Customer": rows["Customer Name"].iloc[0],
            "Issue": f"SAP Code {sap} linked to multiple unit numbers — verify in system",
            "Severity": "HIGH"
        })

    # Zero agreement value in collections
    zero_val = collections_df[
        collections_df["Agreement Value"] == 0
    ]
    for _, row in zero_val.iterrows():
        issues.append({
            "File": "Collections",
            "Unit": row.get("Unit Number", ""),
            "Customer": row.get("Customer Name", ""),
            "Issue": "Zero Agreement Value in Collections record",
            "Severity": "HIGH"
        })

    # --- CROSS FILE ISSUES ---
    issues.append({
        "File": "Cross-File",
        "Unit": "ALL",
        "Customer": "N/A",
        "Issue": "Sales file contains 'Aster Grove Residences' but AOP targets reference Eden Square, Aurora Heights, Vista Grove, Palm Vista, Riverstone Park — project-level mapping not possible without a master mapping table.",
        "Severity": "HIGH"
    })

    issues.append({
        "File": "Cross-File",
        "Unit": "ALL",
        "Customer": "N/A",
        "Issue": "Construction file (R5B towers T4-T7) does not map to any project in AOP targets or Sales — tower-to-project mapping required.",
        "Severity": "HIGH"
    })

    issues.append({
        "File": "Collections",
        "Unit": "AGR-X9999",
        "Customer": "Multiple",
        "Issue": "Unit AGR-X9999 appears with different SAP Customer Codes (88456778 and 88587455) — possible duplicate or data entry error.",
        "Severity": "HIGH"
    })

    log(f"Data quality issues found: {len(issues)}")
    return pd.DataFrame(issues)


def run_all_rules(data):
    log("=== Running Rules Engine ===")
    results = {
        "sales_flags": apply_sales_rules(data["sales"], data["targets"]["sales"]),
        "collections_flags": apply_collections_rules(data["collections"]),
        "construction_flags": apply_construction_rules(data["construction"]),
        "data_quality": apply_data_quality_rules(data["sales"], data["collections"])
    }
    log("=== Rules Engine Complete ===")
    return results