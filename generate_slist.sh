#!/usr/bin/env bash
set -e
 
mkdir -p cmdb/inventory
 
kubectl get nodes -o wide --no-headers \
| awk '{print $6}' > cmdb/inventory/slist
