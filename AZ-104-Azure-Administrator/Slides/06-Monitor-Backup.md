---
marp: true
theme: default
paginate: true
size: 16:9
style: |
  section { font-size: 26px; padding: 40px 60px 50px; }
  h1 { color: #0078d4; margin-bottom: 0.3em; }
  h2 { color: #106ebe; }
  table { font-size: 21px; }
  img[alt~="center"] { display: block; margin: 0 auto; }
  footer { color: #666; font-size: 14px; }
footer: Azure Administrator (AZ-104) | 06 Monitor & Backup
---

# Module 06
## Monitor & Protect

Know when something breaks — and get data and systems back

---

# Why this is daily work

Without monitoring:

- Users tell you it’s down (too late)
- You don’t know if it was CPU, disk, or a bad deploy
- Nobody knows who changed Prod yesterday

Without backup:

- Ransomware / accidental delete = career-limiting moment

---

# Azure Monitor — one place to look

![center w:1100 Sources flow into metrics and logs, then to insights, alerts and queries](../images/06-monitor/azure-monitor-overview.svg)

---

# Metrics vs logs (practical)

| | Metrics | Logs |
|--|---------|------|
| Feel like | Graphs | Searchable events / tables |
| Example | CPU > 80% | App error messages, Activity log, sign-ins |
| Good for | Capacity, health trends, fast alerts | Root cause, audit, correlation |
| Kept | Platform metrics 93 days | Workspace retention you configure |

You’ll use **both**.

---

# Configure log settings

- **Diagnostic settings** on a resource → choose log categories + metrics → send to:
  **Log Analytics workspace** (query) · **Storage account** (archive) · **Event Hubs** (stream to SIEM)
- **Activity log** → subscription *Export Activity Logs* → same destinations (default view keeps 90 days)
- **VMs** → Azure Monitor Agent + **data collection rule (DCR)** for perf counters, Syslog, Windows events
- Workspace: set **retention** and table plans; use one workspace per environment unless you have reasons not to

---

# Activity log — “who changed what?”

Control-plane history:

- Who created / deleted / modified a resource
- Failed deployments, role assignments, policy denials
- Service health events

Send it to a **Log Analytics workspace** so history isn’t short-lived and you can query it with KQL.

---

# KQL in one picture

![center w:1100 KQL query pipeline from Heartbeat table to VMs that stopped reporting](../images/06-monitor/kql-pipeline.svg)

---

# KQL queries you'll reuse

```kusto
// Who deleted things in the last 24 h?
AzureActivity
| where TimeGenerated > ago(24h) and OperationNameValue endswith "DELETE"
| project TimeGenerated, Caller, OperationNameValue, ResourceGroup, ActivityStatusValue

// Average CPU per VM, 5-minute buckets
Perf
| where ObjectName == "Processor" and CounterName == "% Processor Time"
| summarize avg(CounterValue) by Computer, bin(TimeGenerated, 5m)
| render timechart
```

Portal: **Logs** blade on a resource (scoped) or on the workspace (everything).

---

# Alerts that people actually respond to

![center w:1100 Signal, alert rule, fired alert, alert processing rule, action group](../images/06-monitor/alert-flow.svg)

---

# Alert rule types

| Signal | Example | Notes |
|--------|---------|-------|
| **Metric** | App response time > 2 s for 5 min | Near real time; dynamic thresholds available |
| **Log search** | > 10 failed sign-ins in 15 min | Any KQL query; runs on a schedule |
| **Activity log** | Resource deleted in Prod RG | Also Service Health / Resource Health |

- **Action group:** email/SMS/push/voice, webhook, Logic App, Function, Automation runbook, ITSM
- **Alert processing rule:** suppress notifications during maintenance, or add an action group to every alert in a scope

---

# Insights — curated views

| Insight | Shows |
|---------|-------|
| **VM insights** | Performance charts + dependency **Map** (needs Azure Monitor Agent + DCR) |
| **Storage insights** | Capacity, transactions, latency, availability across accounts |
| **Network insights** | Topology, health and metrics of networking resources |
| **Application Insights** | Requests, failures, dependencies for apps |

Start here before writing queries.

---

# Network Watcher — when “it can’t connect”

![center w:1100 Network Watcher tools mapped to troubleshooting questions](../images/06-monitor/network-watcher-tools.svg)

---

# Backup — protect data and VMs

![center w:1100 Recovery Services vault vs Backup vault, backup policy and restore options](../images/06-monitor/backup-vaults.svg)

---

# Backup operations you'll perform

1. Create the vault **in the same region** as the data source
2. Choose storage redundancy (GRS default; LRS cheaper) **before** protecting items
3. Create a **backup policy** (schedule + retention); enable backup on VMs / file shares
4. Run **Backup now** for a first recovery point
5. **Restore:** new VM, restore disks, replace disks, or file-level recovery
6. Keep **soft delete** on (deleted backup data kept 14 days); consider **immutable vaults**

```bash
az backup protection enable-for-vm -g rg-lab --vault-name rsv-lab --vm vm-web --policy-name DefaultPolicy
```

---

# Backup reports and alerts

- **Backup center** (now in *Resiliency*): one view of jobs, protected items, and policies across vaults
- **Built-in Azure Monitor alerts** for failed backups and restores → route with alert processing rules + action groups
- **Backup reports:** send vault diagnostics to a Log Analytics workspace → workbook with trends, storage use, and policy adherence
- Check the **Backup jobs** list daily; a backup you've never restored is theoretical

---

# Backup vs disaster recovery

| Need | Tool |
|------|------|
| “Restore last night’s data / VM” | **Azure Backup** |
| “Primary region is unavailable — run elsewhere” | **Azure Site Recovery (ASR)** |

Most teams need backup on day one; full DR is a planned project.

---

# Azure Site Recovery — failover to another region

![center w:1100 Site Recovery replication, test failover, failover, commit, re-protect and failback](../images/06-monitor/site-recovery-failover.svg)

---

# Demo (20 min)

1. Open Metrics on a VM or App Service; pin a chart
2. Turn on a **diagnostic setting** → Log Analytics; run a KQL query on `AzureActivity`
3. Create alert + action group (your email); add an **alert processing rule** for a maintenance window
4. Network Watcher → **IP flow verify** and **Connection troubleshoot**
5. Create a Recovery Services vault → enable backup on a lab VM → **Backup now**
6. Walk through ASR: enable replication → **test failover**

---

# Scenarios

1. Finance asks: who deleted the production NSG?
2. Website is up but slow every Monday morning
3. Junior admin wiped a data disk — what should already have been in place?
4. 300 alerts fired during last night's planned patching — how do you stop that next time?
5. Management asks: “If East US goes down, how long until we're back?”

---

# Exam focus (AZ-104)

**Monitor resources**
- ☐ Interpret metrics · configure log settings · query logs (KQL)
- ☐ Alert rules, action groups, alert processing rules
- ☐ Insights for VMs, storage, networks · Network Watcher & Connection monitor

**Backup and recovery**
- ☐ Recovery Services vault · Backup vault · backup policy · backup & restore
- ☐ Site Recovery for Azure resources · failover to a secondary region · backup reports & alerts

---

# Summary

- Metrics for health; logs + KQL for investigation; Activity log for change audit
- Alerts + action groups = on-call awareness; processing rules cut noise
- Network Watcher before randomly opening ports
- Pick the vault by datasource; test restores; ASR for regional DR

---

# Next

➡️ **Module 07 — Daily Playbook** · lab: **[Lab 06](../Labs/06-Monitor-Alerts-and-Backup.md)** · AZ-104 deep dive: [14](../Labs/14-Monitor-Log-Analytics-KQL-Network-Watcher.md) · [15](../Labs/15-Backup-Restore-and-Site-Recovery.md)

Habits, checklists, and a troubleshooting order you can reuse
