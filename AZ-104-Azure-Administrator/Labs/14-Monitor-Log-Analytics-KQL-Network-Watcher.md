# Lab 14 — Monitor: Log Analytics, KQL, Alert Processing & Network Watcher (AZ-104)

**Time:** 60–75 minutes  
**Goal:** Send platform logs to a Log Analytics workspace, query them with KQL, build a log search alert, mute alerts during maintenance, and troubleshoot connectivity with Network Watcher.

**Exam domain:** Monitor and maintain Azure resources (10–15%)

## Prerequisites

- Lab 06 done (action group `ag-lab-<yourname>`)
- A storage account (any from Labs 03/09) and, for Part D, a VM (Lab 13's `vm-sec-<yourname>` is ideal)
- Cloud Shell (Bash)

```bash
RG=rg-lab-<yourname>
LOC=<region>
az monitor log-analytics workspace create -g $RG -n law-lab-<yourname> -l $LOC
LAW_ID=$(az monitor log-analytics workspace show -g $RG -n law-lab-<yourname> --query id -o tsv)
```

---

## Part A — Diagnostic settings (15 min)

1. **Activity log → workspace** (subscription scope):  
   Portal → **Monitor → Activity log → Export Activity Logs → + Add diagnostic setting**
   - Categories: **Administrative**, **Policy**, **Security**
   - Destination: **Send to Log Analytics workspace** → `law-lab-<yourname>`
2. **Blob logs → workspace** (resource scope):
   ```bash
   ST=<your-storage-account>
   ST_ID=$(az storage account show -g $RG -n $ST --query id -o tsv)
   az monitor diagnostic-settings create -n diag-blob-to-law \
     --resource $ST_ID/blobServices/default --workspace $LAW_ID \
     --logs '[{"category":"StorageRead","enabled":true},{"category":"StorageWrite","enabled":true},{"category":"StorageDelete","enabled":true}]' \
     --metrics '[{"category":"Transaction","enabled":true}]'
   ```
3. Generate some activity: upload, download and delete a couple of blobs. Create and delete a tag on the RG.
4. **VM → Azure Monitor Agent** *(if you have a VM)*: VM → **Monitoring → Insights → Enable**. This creates a **data collection rule (DCR)** pointing at your workspace.

> 💡 Exam points:
> - **Metrics** are collected automatically.
> - **Resource logs** need a **diagnostic setting**, with destinations Log Analytics / Storage / Event Hub / partner.
> - Guest OS data needs the **Azure Monitor Agent + a DCR**. The legacy Log Analytics agent is retired.

✅ **Checkpoint:** 2 diagnostic settings exist. Data starts arriving after **5–15 minutes**, so do Part C while you wait.

---

## Part B — KQL in Logs (15 min)

Workspace → **Logs** (switch to **KQL mode**). Run each query and change the time range as needed.

```kusto
// 1. Who changed what in the last 24 h?
AzureActivity
| where TimeGenerated > ago(24h)
| where CategoryValue == "Administrative"
| summarize ops = count() by Caller, OperationNameValue
| order by ops desc
```

```kusto
// 2. Blob deletes, with caller IP
StorageBlobLogs
| where OperationName == "DeleteBlob"
| project TimeGenerated, AccountName, Uri, CallerIpAddress, StatusCode
| order by TimeGenerated desc
```

```kusto
// 3. Storage errors over time (chart)
StorageBlobLogs
| where StatusCode >= 400
| summarize errors = count() by bin(TimeGenerated, 5m), StatusText
| render timechart
```

```kusto
// 4. Is my VM agent alive? (needs Part A step 4)
Heartbeat
| summarize lastSeen = max(TimeGenerated) by Computer
| extend minutesAgo = datetime_diff('minute', now(), lastSeen)
```

Write one query of your own that uses `where`, `summarize`, and `project` or `extend`.

✅ **Checkpoint:** At least three queries return rows. Save one with **Save → Save as query**.

---

## Part C — Log search alert + alert processing rule (15 min)

1. Run query 2 (blob deletes) → **+ New alert rule**
   - Measure: **Table rows** · aggregation **Count** · threshold **> 0** · frequency **5 min**
   - Action group: `ag-lab-<yourname>`
   - Severity **2**, name `alert-blob-delete-<yourname>`
2. Delete a blob → wait ~10 minutes → you receive the email, and the alert shows in **Monitor → Alerts**.
3. **Alert processing rule** for a maintenance window:  
   Monitor → **Alerts → Alert processing rules → + Create**
   - Scope: `rg-lab-<yourname>`
   - Rule type: **Suppress notifications**
   - Schedule: **At a specific time**, now → +1 hour
4. Delete another blob. The alert still **fires** (you can see it in Alerts), but **no email** is sent.

> 💡 Exam points:
> - Alert processing rules **add** or **suppress** action groups on alerts that already fired; they do *not* stop the alert rule from firing.
> - Alert states: New → Acknowledged → Closed.

✅ **Checkpoint:** One alert emailed, a later one suppressed.

---

## Part D — Network Watcher (15 min)

Uses the VM from Lab 13 (or any VM). Network Watcher is enabled automatically per region.

1. **IP flow verify:** would the NSG allow SSH from the internet?
   ```bash
   VM=vm-sec-<yourname>
   az network watcher test-ip-flow -g $RG --vm $VM --direction Inbound --protocol TCP \
     --local 10.50.1.4:22 --remote 203.0.113.10:50000
   ```
   → `Deny` plus the **rule name** that blocked it.
2. **NSG diagnostics** (Portal → Network Watcher → **NSG diagnostics**): same question, but shows every NSG it was evaluated against (subnet + NIC).
3. **Next hop:** done in Lab 13 Part B. Repeat it for `10.50.2.5` → `VnetLocal`.
4. **Connection troubleshoot** (Portal → Network Watcher → **Connection troubleshoot**):
   - Source: your VM → destination: `<storage>.blob.core.windows.net` port **443**
   - It shows reachability, latency and the hop path. It installs the Network Watcher **agent extension** if needed.
5. Read-only tour: **Topology**, **Connection monitor**, **VNet flow logs**.

> 💡 Exam points:
> - **IP flow verify** answers "is an NSG blocking this?"
> - **Next hop** answers "is a route sending traffic somewhere odd?"
> - **Connection troubleshoot** tests end-to-end.
> - New **NSG flow logs** can no longer be created. Use **VNet flow logs** + Traffic analytics.

✅ **Checkpoint:** You can name the NSG rule that denies inbound SSH, and show a successful 443 connection test.

---

## Deliverables

- [ ] Activity log + blob logs flowing into `law-lab-<yourname>`
- [ ] Three KQL queries with results (screenshot) + one saved query of your own
- [ ] Log search alert fired; alert processing rule suppressed the next notification
- [ ] IP flow verify, next hop and connection troubleshoot results

## Cleanup

```bash
az monitor diagnostic-settings delete -n diag-blob-to-law --resource $ST_ID/blobServices/default
az monitor scheduled-query delete -g $RG -n alert-blob-delete-<yourname> --yes
az monitor log-analytics workspace delete -g $RG -n law-lab-<yourname> --yes --force
```

- Monitor → Activity log → Export → delete the subscription diagnostic setting.
- Delete the alert processing rule. If done with Lab 13, delete the VM: `az vm delete -g $RG -n vm-sec-<yourname> --yes`.

## Reflection

1. Which three log sources would you send to a central workspace on day one?
2. Write the KQL you'd run when someone says "a file vanished from storage".
3. Planned patching tonight from 22:00–23:00: which Monitor feature keeps the on-call phone quiet?

➡️ Next: [Lab 15 — Backup restore & Site Recovery](./15-Backup-Restore-and-Site-Recovery.md)
