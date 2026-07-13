#!/usr/bin/env python3

import json

import csv

import os

from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RAW_DIR = os.path.join(BASE_DIR, "raw")

REPORTS_DIR = os.path.join(BASE_DIR, "reports")

# -------------------------------

# Helpers

# -------------------------------

def latest_run_dir(base):

    runs = sorted(

        d for d in os.listdir(base)

        if os.path.isdir(os.path.join(base, d))

    )

    if not runs:

        raise RuntimeError("No raw execution folders found")

    return runs[-1]

def determine_role(hostname):

    h = hostname.lower()

    if "mn" in h:

        return "master"

    if "wn" in h:

        return "worker"

    return "unknown"

def normalize(val):

    if isinstance(val, list):

        return ",".join(val)

    if val is None:

        return ""

    return str(val)

# -------------------------------

# Main

# -------------------------------

def main():

    run_id = latest_run_dir(RAW_DIR)

    raw_path = os.path.join(RAW_DIR, run_id)

    report_path = os.path.join(REPORTS_DIR, run_id)

    os.makedirs(report_path, exist_ok=True)

    records = []

    for fname in sorted(os.listdir(raw_path)):

        if not fname.endswith(".json"):

            continue

        with open(os.path.join(raw_path, fname)) as f:

            rec = json.load(f)

        # Defensive role determination

        rec["ServerRole"] = determine_role(rec.get("HostName", ""))

        records.append(rec)

    if not records:

        raise RuntimeError("No node JSON files found")

    date = datetime.now().strftime("%Y-%m-%d")

    master_json = os.path.join(report_path, f"cmdb_master_{date}.json")

    csv_file = os.path.join(report_path, f"cmdb_master_{date}.csv")

    headers = [

        "HostName",

        "ServerModel",

        "ServerRole",

        "ComputeSerialNumber",

        "PhysicalSerialNumber",

        "BIOSVersion",

        "FWVersion",

        "ILOIP",

        "OSType",

        "OSVersion",

        "NMNETIP",

        "CORENETIP",

        "InternalIP",

    ]

    # Write master JSON

    with open(master_json, "w") as f:

        json.dump(records, f, indent=2)

    # Write CSV (Excel-ready)

    with open(csv_file, "w", newline="") as f:

        writer = csv.writer(f)

        writer.writerow(headers)

        for r in records:

            writer.writerow([normalize(r.get(h)) for h in headers])

    print("✅ CMDB merge & conversion completed")

    print(f"📂 Run ID      : {run_id}")

    print(f"📄 Master JSON : {master_json}")

    print(f"📊 CSV (Excel) : {csv_file}")

if __name__ == "__main__":

    main()
