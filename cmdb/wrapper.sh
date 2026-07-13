#!/bin/bash
 
###############################################################################
# ENTERPRISE CMDB END-TO-END WRAPPER
#
# FULL FLOW INCLUDED
#
# FEATURES
# --------
# ✔ Generate inventory using generate_slist.sh
# ✔ Validate inventory
# ✔ Playbook syntax validation
# ✔ Connectivity validation
# ✔ Execute CMDB playbook
# ✔ Fix permissions
# ✔ Generate enterprise CSV
# ✔ Generate cluster-based final CSV
#
# FOLDER STRUCTURE
# ----------------
# /home/eccd/cmdb/cmdb_final
# ├── generate_slist.sh
# ├── cmdb/
# │   ├── inventory/slist
# │   ├── playbooks/
# │   ├── mergeV_New.py
# │   ├── raw/
# │   └── reports/
#
# EXECUTION
# ---------
# chmod +x run_cmdb.sh
# ./run_cmdb.sh
###############################################################################
 
set -e
 
###############################################################################
# COLORS
###############################################################################
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'
 
###############################################################################
# BASE DIRECTORY
###############################################################################
CMDB_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
BASE_DIR="$(dirname "$CMDB_DIR")"
 
###############################################################################
# PATHS
###############################################################################
SLIST_SCRIPT="${BASE_DIR}/generate_slist.sh"
 
CMDB_DIR="${BASE_DIR}/cmdb"
 
PLAYBOOK="${CMDB_DIR}/playbooks/cmdb_collection_Serial_extend.yaml"
 
INVENTORY="${CMDB_DIR}/inventory/slist"
 
MERGE_SCRIPT="${CMDB_DIR}/mergeV_New.py"
 
RAW_DIR="${CMDB_DIR}/raw"
 
REPORTS_DIR="${CMDB_DIR}/reports"
 
###############################################################################
# HELPERS
###############################################################################
print_header() {
 
    echo
    echo -e "${GREEN}===========================================================${NC}"
    echo -e "${GREEN}$1${NC}"
    echo -e "${GREEN}===========================================================${NC}"
    echo
}
 
fail_exit() {
 
    echo
    echo -e "${RED}ERROR: $1${NC}"
    echo
    exit 1
}
 
###############################################################################
# STEP 1 - GENERATE INVENTORY
###############################################################################
print_header "STEP 1 - GENERATING INVENTORY"
 
[[ -f "$SLIST_SCRIPT" ]] \
|| fail_exit "generate_slist.sh not found"
 
chmod 755 "$SLIST_SCRIPT"
 
cd "$BASE_DIR"
 
./generate_slist.sh \
|| fail_exit "Inventory generation failed"
 
###############################################################################
# STEP 2 - VALIDATE INVENTORY
###############################################################################
print_header "STEP 2 - VALIDATING INVENTORY"
 
[[ -f "$INVENTORY" ]] \
|| fail_exit "Inventory file not found: $INVENTORY"
 
ansible -i "$INVENTORY" all --list-hosts \
|| fail_exit "Inventory validation failed"
 
###############################################################################
# STEP 3 - PLAYBOOK VALIDATION
###############################################################################
print_header "STEP 3 - PLAYBOOK SYNTAX CHECK"
 
[[ -f "$PLAYBOOK" ]] \
|| fail_exit "Playbook not found"
 
ansible-playbook --syntax-check "$PLAYBOOK" \
|| fail_exit "Playbook syntax validation failed"
 
###############################################################################
# STEP 4 - CONNECTIVITY VALIDATION
###############################################################################
print_header "STEP 4 - CONNECTIVITY VALIDATION"
 
ansible -i "$INVENTORY" all -m ping \
|| fail_exit "Connectivity validation failed"
 
###############################################################################
# STEP 5 - EXECUTE PLAYBOOK
###############################################################################
print_header "STEP 5 - EXECUTING CMDB PLAYBOOK"
 
cd "$CMDB_DIR"
 
ansible-playbook -b -i "$INVENTORY" "$PLAYBOOK" \
|| fail_exit "Playbook execution failed"
 
###############################################################################
# STEP 6 - FIX PERMISSIONS
###############################################################################
print_header "STEP 6 - FIXING PERMISSIONS"
 
sudo chown -R eccd:eccd "$RAW_DIR" "$REPORTS_DIR" 2>/dev/null || true
 
###############################################################################
# STEP 7 - EXECUTE MERGE SCRIPT
###############################################################################
print_header "STEP 7 - GENERATING ENTERPRISE CSV"
 
[[ -f "$MERGE_SCRIPT" ]] \
|| fail_exit "Merge script not found"
 
chmod 755 "$MERGE_SCRIPT"
 
cd "$CMDB_DIR"
 
./mergeV_New.py \
|| fail_exit "Merge script execution failed"
 
###############################################################################
# STEP 8 - LOCATE FINAL CSV
###############################################################################
print_header "STEP 8 - LOCATING FINAL CSV"
 
LATEST_RUN=$(ls -1 "$REPORTS_DIR" | sort | tail -1)
 
[[ -n "$LATEST_RUN" ]] \
|| fail_exit "Could not determine latest report folder"
 
LATEST_REPORT_DIR="${REPORTS_DIR}/${LATEST_RUN}"
 
CSV_FILE=$(find "$LATEST_REPORT_DIR" -name "cmdb_master_*.csv" | head -1)
 
[[ -f "$CSV_FILE" ]] \
|| fail_exit "Enterprise CSV not found"
 
###############################################################################
# STEP 9 - GENERATE FINAL CLUSTER CSV
###############################################################################
print_header "STEP 9 - GENERATING FINAL CLUSTER CSV"
 
read -p "Enter Cluster Name for report file: " CLUSTER_NAME
 
[[ -n "$CLUSTER_NAME" ]] \
|| fail_exit "Cluster name cannot be empty"
 
FINAL_CSV="${BASE_DIR}/${CLUSTER_NAME}_cmdb_master.csv"
 
cp "$CSV_FILE" "$FINAL_CSV" \
|| fail_exit "Failed to create final cluster CSV"
 
###############################################################################
# STEP 10 - FINAL SUMMARY
###############################################################################
print_header "CMDB EXECUTION COMPLETED SUCCESSFULLY"
 
echo -e "${GREEN}Inventory:${NC}"
echo "$INVENTORY"
 
echo
echo -e "${GREEN}Playbook:${NC}"
echo "$PLAYBOOK"
 
echo
echo -e "${GREEN}Merge Script:${NC}"
echo "$MERGE_SCRIPT"
 
echo
echo -e "${GREEN}Latest Run Folder:${NC}"
echo "$LATEST_RUN"
 
echo
echo -e "${GREEN}Enterprise CSV:${NC}"
echo "$CSV_FILE"
 
echo
echo -e "${GREEN}Final Cluster CSV:${NC}"
echo "$FINAL_CSV"
 
echo
echo -e "${YELLOW}Optional SCP Command:${NC}"
echo
echo "scp \"$FINAL_CSV\" user@server:/home/ccdadmin/CMDB/Reports/"
echo
