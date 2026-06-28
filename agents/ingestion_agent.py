import pandas as pd
from config import FILES
from utils.helpers import log

def load_sales():
    log("Loading Sales data...")
    df = pd.read_excel(FILES["sales"], sheet_name="Sales Dump")
    df.columns = df.columns.str.strip()
    log(f"Sales loaded: {len(df)} records")
    return df

def load_construction():
    log("Loading Construction data...")
    raw = pd.read_excel(FILES["construction"], sheet_name="R5B - Daily targets", header=None)
    
    # Find header row
    header_row = None
    for i, row in raw.iterrows():
        if 'Tower' in row.values and 'Activity' in row.values:
            header_row = i
            break
    
    if header_row is None:
        log("WARNING: Could not find header row in construction sheet")
        return pd.DataFrame()
    
    df = raw.copy()
    df.columns = raw.iloc[header_row]
    df = df.iloc[header_row + 1:].reset_index(drop=True)
    df.columns = [str(c).strip() for c in df.columns]
    
    # Keep only valid tower rows T4-T7
    df = df[df["Tower"].isin(["T4", "T5", "T6", "T7"])]
    df = df[df["Activity"].notna()]
    
    # CRITICAL: Remove daily layout rows - they have numeric Activity values
    df = df[~df["Activity"].apply(lambda x: str(x).strip().isdigit())]
    
    # Keep only rows with Planned Cost (summary rows only)
    df = df[df["Planned Cost INR"].notna()]
    df = df[df["Planned Cost INR"] != 0]
    
    df = df.reset_index(drop=True)
    log(f"Construction loaded: {len(df)} records")
    return df

def load_collections():
    log("Loading Collections data...")
    # Read raw to find header row
    raw = pd.read_excel(FILES["collections"], sheet_name="Collections Tracker", header=None)
    
    # Find row containing 'Project Name'
    header_row = None
    for i, row in raw.iterrows():
        if any("Project Name" in str(val) for val in row.values):
            header_row = i
            break
    
    if header_row is None:
        log("WARNING: Could not find header in collections sheet")
        return pd.DataFrame()
    
    df = pd.read_excel(FILES["collections"], sheet_name="Collections Tracker", header=header_row)
    df.columns = df.columns.str.strip()
    df = df[df["Project Name"].notna()]
    df = df[df["Project Name"] != "Project Name"]
    df = df.reset_index(drop=True)
    log(f"Collections loaded: {len(df)} records")
    return df

def load_targets():
    log("Loading Targets data...")
    summary = pd.read_excel(FILES["targets"], sheet_name="Summary Targets", header=1)
    sales_t = pd.read_excel(FILES["targets"], sheet_name="Sales Targets", header=1)
    collections_t = pd.read_excel(FILES["targets"], sheet_name="Collections Targets", header=1)
    construction_t = pd.read_excel(FILES["targets"], sheet_name="Construction CoC Targets", header=1)
    ncf_t = pd.read_excel(FILES["targets"], sheet_name="NCF Details Target", header=1)
    log("Targets loaded: all sheets")
    return {
        "summary": summary,
        "sales": sales_t,
        "collections": collections_t,
        "construction": construction_t,
        "ncf": ncf_t
    }

def load_all():
    log("=== Starting Data Ingestion ===")
    data = {
        "sales": load_sales(),
        "construction": load_construction(),
        "collections": load_collections(),
        "targets": load_targets()
    }
    log("=== Ingestion Complete ===")
    return data