from svgkit import D


def azure_monitor():
    d = D("06-monitor/azure-monitor-overview.svg", 1200, 520, "Azure Monitor: data sources flow into metrics and logs, then to insights, alerts and queries")
    d.group(30, 30, 290, 460, "Sources", "gray")
    srcs = [("Applications", "Application Insights"), ("VMs", "Azure Monitor Agent + DCR"),
            ("Azure resources", "platform metrics + resource logs"), ("Subscription", "Activity log"),
            ("Microsoft Entra ID", "sign-in & audit logs")]
    for i, (t, s) in enumerate(srcs):
        d.box(50, 60 + i * 84, 250, 72, t, [s], "gray", ts=16, ls=13)
    d.group(400, 30, 380, 460, "Data platform", "blue")
    d.box(425, 80, 330, 150, "Metrics", ["numbers over time", "near real-time · charts & alerts", "platform metrics kept 93 days"],
          "blue", ts=20, ls=14)
    d.box(425, 280, 330, 170, "Logs", ["Log Analytics workspace", "tables you query with KQL", "Activity log, resource logs,",
                                       "VM perf & events, app traces"], "navy", ts=20, ls=14)
    d.arrow([(323, 150), (421, 150)], "blue", sw=3)
    d.arrow([(323, 350), (421, 350)], "navy", "diagnostic settings", sw=3, lpos=(372, 338), ls=12)
    d.group(860, 30, 310, 460, "Use", "green")
    uses = [("Insights", "VM · Storage · Network"), ("Metrics explorer", "& Workbooks / dashboards"),
            ("Alerts", "metric · log · activity"), ("Log queries (KQL)", "investigate & root-cause"),
            ("Export", "Storage · Event Hubs")]
    for i, (t, s) in enumerate(uses):
        d.box(880, 60 + i * 84, 270, 72, t, [s], "green", ts=16, ls=13)
    d.arrow([(758, 150), (856, 150)], "green", sw=3)
    d.arrow([(758, 360), (856, 360)], "green", sw=3)
    return d


def alerts():
    d = D("06-monitor/alert-flow.svg", 1200, 430, "Alert flow: signal, alert rule, fired alert, alert processing rule, action group")
    steps = [(30, 200, "Signal", ["Metric", "Log query", "Activity log", "Resource health"], "gray"),
             (270, 230, "Alert rule", ["Scope: what to watch", "Condition + threshold", "Severity Sev0 – Sev4",
                                       "Check frequency"], "blue"),
             (540, 170, "Fired alert", ["New", "Acknowledged", "Closed"], "red"),
             (750, 200, "Alert processing rule", ["Suppress during", "maintenance windows", "Add action groups", "at scale"],
              "gold"),
             (990, 180, "Action group", ["Email · SMS · push", "voice · webhook", "Logic App · Function", "Runbook · ITSM"],
              "green")]
    for x, w, t, ls, c in steps:
        d.box(x, 60, w, 250, t, ls, c, ts=19, ls=15)
    for a, b in ((232, 266), (502, 536), (712, 746), (952, 986)):
        d.arrow([(a, 185), (b, 185)], "gray", sw=3)
    d.text(600, 370, "Alert on what users feel (availability, latency, errors) — not every CPU blip.", 18, 700, "navy")
    d.text(600, 405, "One action group can be reused by many alert rules.", 15, 400, "muted")
    return d


def kql():
    d = D("06-monitor/kql-pipeline.svg", 1200, 500, "KQL query pipeline: table, where, summarize, where, result")
    d.rect(30, 30, 650, 190, "navy", solid=True)
    q = ["Heartbeat", "| where TimeGenerated > ago(1h)", "| summarize LastSeen = max(TimeGenerated) by Computer",
         "| where LastSeen < ago(15m)", "| order by LastSeen asc"]
    d.text(55, 70, q, 17, 400, "white", "start", mono=True, lh=1.55)
    d.box(710, 30, 460, 190, "Operators you'll use daily", ["where · project · extend · order by · top",
                                                            "summarize count() by bin(TimeGenerated, 5m)",
                                                            "join · distinct · render timechart"], "blue", ts=18, ls=15)
    stages = [("Heartbeat", "every VM, every minute", 12), ("where", "last hour only", 8), ("summarize", "1 row per computer", 4),
              ("where", "silent > 15 min", 1)]
    for i, (t, s, n) in enumerate(stages):
        x = 30 + i * 290
        d.box(x, 260, 240, 210, "", [], "teal")
        d.text(x + 120, 290, t, 18, 700, "teal", mono=True)
        d.text(x + 120, 313, s, 13, 400, "body")
        for k in range(n):
            d.rect(x + 25 + (k % 4) * 50, 330 + (k // 4) * 32, 42, 22, "teal", solid=i == 3, rx=4)
        if i < 3:
            d.arrow([(x + 243, 365), (x + 287, 365)], "teal", sw=3)
    d.text(1035, 450, "= VMs that stopped reporting", 13, 700, "teal")
    return d


def network_watcher():
    d = D("06-monitor/network-watcher-tools.svg", 1200, 470, "Network Watcher tools mapped to the troubleshooting question they answer")
    cards = [("Would the NSG allow this packet?", "IP flow verify", "blue"),
             ("Which rules really apply to this NIC?", "Effective security rules", "blue"),
             ("Where does the packet go next?", "Next hop", "teal"),
             ("Can A reach B right now?", "Connection troubleshoot", "teal"),
             ("Is it reachable over time?", "Connection monitor", "purple"),
             ("What traffic actually flowed?", "VNet flow logs + Traffic analytics", "purple")]
    for i, (q, t, c) in enumerate(cards):
        x = 30 + (i % 3) * 385
        y = 30 + (i // 3) * 210
        d.rect(x, y, 365, 185, c)
        d.text(x + 182, y + 55, q, 16, 600, "body")
        d.arrow([(x + 182, y + 72), (x + 182, y + 102)], c, sw=3)
        d.rect(x + 25, y + 108, 315, 52, c, solid=True)
        d.text(x + 182, y + 141, t, 17 if len(t) < 28 else 15, 700, "white")
    d.text(600, 458, "NSG flow logs retire 30 Sep 2027 and new ones can't be created — use VNet flow logs.", 15, 600, "muted")
    return d


def backup_vaults():
    d = D("06-monitor/backup-vaults.svg", 1200, 520, "Recovery Services vault versus Backup vault datasources, policy and restore options")
    d.group(30, 30, 560, 300, "Recovery Services vault", "blue")
    rsv = ["Azure VMs", "SQL Server in Azure VM", "SAP HANA in Azure VM", "Azure Files", "On-prem: MARS · MABS · DPM",
           "Also hosts Azure Site Recovery"]
    for i, t in enumerate(rsv):
        d.pill(310, 75 + i * 42, t, "blue" if i < 5 else "navy", 15, solid=i == 5, w=420)
    d.group(610, 30, 560, 300, "Backup vault", "teal")
    bv = ["Azure Managed Disks", "Azure Blobs", "Azure Database for PostgreSQL", "AKS clusters"]
    for i, t in enumerate(bv):
        d.pill(890, 75 + i * 42, t, "teal", 15, solid=False, w=420)
    d.text(890, 280, ["Pick the vault by datasource —", "not by preference."], 15, 600, "teal")
    d.box(30, 360, 640, 140, "Backup policy = schedule + retention", [], "gold", ts=18, valign="top")
    for i, (t, c) in enumerate([("Daily · 30 d", "gold"), ("Weekly · 12 w", "gold"), ("Monthly · 12 m", "gold"),
                                ("Yearly · 7 y", "gold")]):
        d.pill(110 + i * 160, 445, t, c, 15, w=145)
    d.box(700, 360, 470, 140, "Restore options (VM)", ["Create a new VM", "Restore disks · Replace existing disks",
                                                       "File-level recovery (mount a recovery point)"], "green", ts=18, ls=14)
    return d


def asr():
    d = D("06-monitor/site-recovery-failover.svg", 1200, 470, "Azure Site Recovery replicates VMs to a secondary region and fails over")
    d.group(30, 30, 430, 250, "Primary region: East US", "blue")
    for i in range(3):
        d.vm(110 + i * 120, 110, 1.0)
        d.text(110 + i * 120, 160, ["web", "app", "db"][i], 14, 600, "ink")
        d.cyl(110 + i * 120, 215, 26, 32, "blue")
    d.group(740, 30, 430, 250, "Secondary region: West US", "gray")
    for i in range(3):
        d.rect(780 + i * 120, 80, 100, 90, "gray", dash=True, fill="#FFFFFF")
        d.text(830 + i * 120, 130, "VM after", 12, 600, "muted")
        d.text(830 + i * 120, 146, "failover", 12, 600, "muted")
        d.cyl(830 + i * 120, 215, 26, 32, "gray")
    d.arrow([(463, 200), (737, 200)], "purple", "continuous replication", sw=4, lpos=(600, 185))
    d.text(600, 235, ["recovery points:", "crash- & app-consistent"], 13, 400, "purple")
    steps = ["Enable replication", "Test failover", "Failover", "Commit", "Re-protect", "Failback"]
    subs = ["into vault", "isolated VNet", "pick a point", "lock it in", "reverse sync", "go home"]
    for i, (s, sb) in enumerate(zip(steps, subs)):
        x = 30 + i * 193
        d.box(x, 330, 175, 90, s, [sb], "purple", solid=i in (1, 2), ts=16, ls=13)
        d.badge(x + 20, 330, i + 1, "navy", r=14, size=14)
        if i < 5:
            d.arrow([(x + 177, 375), (x + 191, 375)], "gray", sw=2.5)
    d.text(600, 455, "Recovery plan = which VMs fail over, in what order, with which scripts. Test failover never touches production.",
           14, 400, "muted")
    return d


def troubleshoot():
    d = D("07-playbook/troubleshooting-ladder.svg", 1200, 545, "Six-step troubleshooting order with the Azure tool for each step")
    steps = [("What changed?", "Activity log · recent deployments · change analysis", "purple"),
             ("Is it up?", "Resource health · metrics · VM / app status", "blue"),
             ("Can it connect?", "NSG effective rules · DNS · Next hop · LB probe", "teal"),
             ("Is it authorized?", "RBAC 'Check access' · SAS expiry · managed identity", "gold"),
             ("Is it capacity?", "CPU / memory · throttling · disk full · quotas", "orange"),
             ("Recover", "restart · scale · redeploy · restore backup · failover", "green")]
    for i, (t, tool, c) in enumerate(steps):
        y = 30 + i * 80
        x = 30 + i * 40
        d.rect(x, y, 380, 64, c, solid=True)
        d.badge(x + 32, y + 32, i + 1, "white", r=18, size=1)
        d.text(x + 32, y + 40, str(i + 1), 20, 700, c)
        d.text(x + 66, y + 41, t, 21, 700, "white", "start")
        d.arrow([(x + 383, y + 32), (623, y + 32)], c, sw=2.5)
        d.rect(626, y, 544, 64, c)
        d.text(646, y + 40, tool, 16, 600, "ink", "start")
    d.text(600, 532, "Work top to bottom. Don't open ports at step 1.", 17, 700, "navy")
    return d


def capstone():
    d = D("07-playbook/capstone-architecture.svg", 1200, 540, "Capstone lab architecture in one resource group")
    d.group(30, 30, 1140, 490, "rg-lab-<you>   ·   tags: Owner=<you>  Env=Lab", "navy", dash=False)
    d.group(60, 80, 620, 310, "vnet-lab  ·  10.10.0.0/16", "blue")
    d.group(85, 120, 280, 240, "snet-app  +  nsg-app", "teal", ls=13)
    d.vm(225, 205, 1.1)
    d.text(225, 255, ["vm-web  or  App Service", "(VNet integration)"], 14, 600, "ink")
    d.text(225, 320, "SSH only via Bastion / your IP", 12, 400, "muted")
    d.group(385, 120, 270, 240, "snet-data", "teal", ls=13)
    d.cyl(520, 210, 30, 38, "teal")
    d.text(520, 260, ["private endpoint", "10.10.2.4"], 14, 600, "ink")
    d.box(720, 80, 420, 95, "Storage account", ["private container · public access off"], "blue", ts=18, ls=14)
    d.arrow([(553, 205), (700, 205), (700, 128), (716, 128)], "green", sw=3)
    d.box(720, 195, 420, 95, "Log Analytics + alert rule", ["CPU > 80% or availability → action group (email)"], "orange", ts=18, ls=14)
    d.box(720, 310, 420, 80, "Recovery Services vault", ["daily VM backup policy"], "purple", ts=18, ls=14)
    pills = [("Budget alert", "gold"), ("Lock: CanNotDelete", "orange"), ("Policy: require tag Env", "teal"),
             ("Delete RG when done", "red")]
    for i, (t, c) in enumerate(pills):
        d.pill(170 + i * 280, 440, t, c, 16, w=250)
    d.text(600, 495, "Build it, break it, fix it with the troubleshooting ladder — then delete the whole RG.", 15, 600, "muted")
    return d


def build():
    return [azure_monitor(), alerts(), kql(), network_watcher(), backup_vaults(), asr(), troubleshoot(), capstone()]
