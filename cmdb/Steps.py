### Steps of Operation

1. **Extract the CMDB package**

```bash
mv cmbd_final.tar.gz /tmp
cd /tmp
tar -xzvf cmdb_final.tar.gz
cd cmdb_final/cmdb
```

2. **Run the wrapper**

```bash
./wrapper.sh
```

3. **Generate or validate inventory**

The wrapper validates:

```text
inventory/slist
```

4. **Detect node roles**

Node type is identified from hostname:

```text
mn → Master
wn → Worker
sn/st → Storage
```

5. **Discover interfaces**

The wrapper checks interfaces from sample master, worker, and storage nodes.

6. **Map IP interfaces**

Map required IP fields:

```text
InternalIP
NMNETIP
CORENETIP
```

7. **Run syntax check**

Wrapper validates the playbook before execution.

8. **Execute CMDB playbook**

The playbook collects hardware, OS, serial, network, CPU, memory, storage, NIC, and HBA details.

9. **Generate raw JSON**

Output location:

```text
cmdb/raw/<timestamp>/
```

10. **Generate final CSV**

The merge script creates:

```text
cmdb/reports/<timestamp>/cmdb_master_<date>.csv
```

11. **Use final report**

The CSV can be imported into Excel or shared as the CMDB inventory report.
