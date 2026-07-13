#!/usr/bin/env python3
 
###############################################################################
# ENTERPRISE CMDB MERGE & CSV GENERATOR
#
# FEATURES
# --------
# ✔ Reads latest raw execution folder
# ✔ Merges all node JSON files
# ✔ Generates enterprise CMDB CSV
# ✔ Keeps non-mapped fields blank
# ✔ Stable hostname sorting
# ✔ UTF-8 safe CSV
# ✔ Excel-friendly output
#
# EXECUTION
# ---------
# python3 merge_convert.py
###############################################################################
 
import json
import csv
import os
from datetime import datetime
 
###############################################################################
# PATHS
###############################################################################
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
 
RAW_DIR = os.path.join(BASE_DIR, "raw")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
 
###############################################################################
# HELPERS
###############################################################################
def latest_run_dir(base_dir):
 
    if not os.path.exists(base_dir):
        raise RuntimeError(f"Raw directory not found: {base_dir}")
 
    runs = sorted(
        d for d in os.listdir(base_dir)
        if os.path.isdir(os.path.join(base_dir, d))
    )
 
    if not runs:
        raise RuntimeError("No raw execution folders found")
 
    return runs[-1]
 
 
def normalize(value):
 
    if isinstance(value, list):
        return ",".join(str(v) for v in value)
 
    if value is None:
        return ""
 
    return str(value)
 
 
###############################################################################
# MAIN
###############################################################################
def main():
 
    ###########################################################################
    # LATEST RAW EXECUTION
    ###########################################################################
    run_id = latest_run_dir(RAW_DIR)
 
    raw_path = os.path.join(RAW_DIR, run_id)
    report_path = os.path.join(REPORTS_DIR, run_id)
 
    os.makedirs(report_path, exist_ok=True)
 
    print(f"\n📂 Latest CMDB Run : {run_id}")
    print(f"📥 Reading JSONs   : {raw_path}")
 
    ###########################################################################
    # READ JSON FILES
    ###########################################################################
    records = []
 
    json_files = sorted(
        f for f in os.listdir(raw_path)
        if f.endswith(".json")
    )
 
    if not json_files:
        raise RuntimeError("No JSON files found")
 
    for fname in json_files:
 
        full_path = os.path.join(raw_path, fname)
 
        try:
            with open(full_path, "r") as f:
                rec = json.load(f)
 
        except Exception as e:
            print(f"❌ Failed to parse {fname}: {e}")
            continue
 
        records.append(rec)
 
    if not records:
        raise RuntimeError("No valid records found")
 
    ###########################################################################
    # SORT RECORDS
    ###########################################################################
    records = sorted(
        records,
        key=lambda x: x.get("HostName", "")
    )
 
    ###########################################################################
    # ENTERPRISE CSV HEADERS
    ###########################################################################
    headers = [
 
        "Application / Service Name",
        "CNIS/Non-CNIS",
        "Environment",
        "Region / Site / Data Center",
 
        "HWType",
        "Model Family / Platform",
        "Primary Role / Function",
        "Hostname",
 
        "Vendor / OEM",
        "Hardware SKU / Part Number",
 
        "Serial Number / Service Tag / Asset ID",
 
        "Quantity",
 
        "HW Contract Support Vendor",
        "Deployment Date",
        "HW Support Contract ID",
 
        "Warranty End Date",
        "Contract / Maintenance End Date",
 
        "End of Sale Date",
        "End of Support / Last Date of Support",
 
        "Extended Support Available? (Y/N)",
        "Extended Support End Date",
        "Extended Support Limitations",
 
        "Last Validated Date",
        "Additional Comments",
 
        "KVMVersion",
        "ClusterName",
 
        "OEMSupportContractID",
        "OEMSupportEOL",
 
        "OSVendorSupport",
        "OSEOL",
 
        "VirtualPod",
 
        "BIOSVersion",
 
        "CPU",
        "Memory",
 
        "SlotsAvailable",
        "SlotsUsed",
 
        "StorageSATA",
        "StorageSAS",
 
        "NetworkCard",
        "HBACard",
 
        "iDracILOIP",
 
        "FWVersion",
 
        "OSType",
        "OSVersion",
 
        "NmnetIP",
        "CornetIP",
        "InternalIP",
 
        "ReplicationIP",
        "BackupIP",
 
        "ServerType"
    ]
 
    ###########################################################################
    # ENTERPRISE FIELD MAPPING
    ###########################################################################
    mapped_records = []
 
    for r in records:
 
        mapped = {
 
            ###################################################################
            # POPULATED FIELDS
            ###################################################################
            "HWType":
                r.get("ServerModel", ""),
 
            "Model Family / Platform":
                r.get("ServerModel", ""),
 
            "Primary Role / Function":
                r.get("ServerRole", ""),
 
            "Hostname":
                r.get("HostName", ""),
 
            "Serial Number / Service Tag / Asset ID":
                r.get("PhysicalSerialNumber", ""),
 
            "BIOSVersion":
                r.get("BIOSVersion", ""),
 
            "CPU":
                r.get("CPU", ""),
 
            "Memory":
                r.get("Memory", ""),
 
            "SlotsAvailable":
                r.get("SlotsAvailable", ""),
 
            "SlotsUsed":
                r.get("SlotsUsed", ""),
 
            "StorageSATA":
                r.get("StorageSATA", ""),
 
            "StorageSAS":
                r.get("StorageSAS", ""),
 
            "NetworkCard":
                r.get("NetworkCard", ""),
 
            "HBACard":
                r.get("HBACard", ""),
 
            "iDracILOIP":
                r.get("ILOIP", ""),
 
            "FWVersion":
                r.get("FWVersion", ""),
 
            "OSType":
                r.get("OSType", ""),
 
            "OSVersion":
                r.get("OSVersion", ""),
 
            "NmnetIP":
                r.get("NMNETIP", ""),
 
            "CornetIP":
                r.get("CORENETIP", ""),
 
            "InternalIP":
                r.get("InternalIP", ""),
 
            "ServerType":
                r.get("ServerRole", ""),
 
        }
 
        mapped_records.append(mapped)
 
    ###########################################################################
    # OUTPUT FILES
    ###########################################################################
    date = datetime.now().strftime("%Y-%m-%d")
 
    master_json = os.path.join(
        report_path,
        f"cmdb_master_{date}.json"
    )
 
    csv_file = os.path.join(
        report_path,
        f"cmdb_master_{date}.csv"
    )
 
    ###########################################################################
    # WRITE MASTER JSON
    ###########################################################################
    with open(master_json, "w") as f:
        json.dump(records, f, indent=2)
 
    ###########################################################################
    # WRITE ENTERPRISE CSV
    ###########################################################################
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
 
        writer = csv.writer(f)
 
        writer.writerow(headers)
 
        for rec in mapped_records:
 
            row = [
                normalize(rec.get(h))
                for h in headers
            ]
 
            writer.writerow(row)
 
    ###########################################################################
    # FINAL OUTPUT
    ###########################################################################
    print("\n✅ Enterprise CMDB generation completed\n")
 
    print(f"📂 Run ID        : {run_id}")
    print(f"📄 Master JSON   : {master_json}")
    print(f"📊 Enterprise CSV: {csv_file}")
    print(f"🖥️ Total Nodes   : {len(records)}\n")
 
 
###############################################################################
# ENTRY
###############################################################################
if __name__ == "__main__":
    main()
