from svgkit import D


def course_map():
    d = D("00-intro/course-map.svg", 1200, 480, "Course map: seven modules mapped to the five AZ-104 exam domains")
    mods = [("01", "Fundamentals", "& governance"), ("02", "Identity", "& access"), ("03", "Storage", ""),
            ("04", "Compute", ""), ("05", "Networking", ""), ("06", "Monitor", "& backup"), ("07", "Playbook", "+ capstone")]
    xs = [100 + i * 166.67 for i in range(7)]
    d.line([(xs[0], 90), (xs[-1], 90)], "#C8C6C4", sw=8)
    for i, (n, a, b) in enumerate(mods):
        d.add(f'<circle cx="{xs[i]}" cy="90" r="36" fill="{"#243A5E" if i == 6 else "#0078D4"}" stroke="#FFFFFF" stroke-width="4"/>')
        d.text(xs[i], 99, n, 24, 700, "white")
        d.text(xs[i], 160, a, 19, 700, "ink")
        if b:
            d.text(xs[i], 184, b, 16, 400, "muted")
        d.line([(xs[i], 196), (xs[i], 228)], "#A19F9D", sw=2, dash=True)
    d.text(30, 250, "AZ-104 exam domains (skills measured as of April 2026)", 15, 600, "muted", "start")
    segs = [(30, 337, "Identities & governance", "20–25%", "purple"),
            (350, 517, "Storage", "15–20%", "teal"),
            (530, 683, "Compute", "20–25%", "blue"),
            (696, 850, "Networking", "15–20%", "green"),
            (863, 1017, "Monitor", "10–15%", "orange"),
            (1030, 1170, "All domains", "hands-on", "gray")]
    for x1, x2, name, pct, c in segs:
        d.rect(x1, 264, x2 - x1, 84, c, solid=True)
        d.text((x1 + x2) / 2, 298, name, 17, 700, "white")
        d.text((x1 + x2) / 2, 328, pct, 20, 700, "white")
    steps = ["Why it matters", "How it works", "Demo", "Lab", "Scenario"]
    d.text(600, 395, "Every module follows the same rhythm", 15, 600, "muted")
    for i, s in enumerate(steps):
        cx = 200 + i * 200
        d.pill(cx, 435, f"{i + 1}  {s}", "navy", 16, w=170)
        if i < 4:
            d.arrow([(cx + 88, 435), (cx + 110, 435)], "gray", sw=2.5)
    return d


def cloud_models():
    d = D("01-fundamentals/shared-responsibility.svg", 1200, 600, "Shared responsibility: who manages each layer in on-premises, IaaS, PaaS and SaaS")
    rows = ["Data & access", "Applications", "Runtime & middleware", "Operating system", "Virtualization / hosts", "Network & physical DC"]
    cols = [("On-premises", 6, "Your own datacenter"), ("IaaS", 4, "Azure Virtual Machines"),
            ("PaaS", 2, "App Service, Azure SQL"), ("SaaS", 1, "Microsoft 365")]
    x0, cw, gap = 290, 210, 15
    for j, (name, _, _) in enumerate(cols):
        x = x0 + j * (cw + gap)
        d.rect(x, 20, cw, 56, "navy", solid=True)
        d.text(x + cw / 2, 56, name, 22, 700, "white")
    for i, r in enumerate(rows):
        y = 92 + i * 70
        d.text(272, y + 38, r, 18, 600, "ink", "end")
        for j, (_, you, _) in enumerate(cols):
            x = x0 + j * (cw + gap)
            mine = i < you
            if mine:
                d.rect(x, y, cw, 60, "blue", solid=True)
                d.text(x + cw / 2, y + 37, "You", 18, 700, "white")
            else:
                d.rect(x, y, cw, 60, "gray")
                d.text(x + cw / 2, y + 37, "Microsoft", 17, 400, "muted")
    for j, (_, _, ex) in enumerate(cols):
        x = x0 + j * (cw + gap)
        d.text(x + cw / 2, 532, ex, 15, 400, "muted", italic=True)
    d.rect(290, 556, 22, 22, "blue", solid=True, rx=4)
    d.text(322, 573, "You manage", 16, 600, "ink", "start")
    d.rect(460, 556, 22, 22, "gray", rx=4)
    d.text(492, 573, "Microsoft manages", 16, 600, "ink", "start")
    d.text(1150, 573, "Your data, identities and access are always your job.", 16, 600, "blue", "end")
    return d


def hierarchy():
    d = D("01-fundamentals/resource-hierarchy.svg", 1200, 540, "Azure resource hierarchy: tenant, management groups, subscriptions, resource groups and resources")
    levels = [("Tenant", 30), ("Root MG", 115), ("Mgmt groups", 200), ("Subscriptions", 285), ("Resource groups", 370), ("Resources", 455)]
    notes = ["Identities live here (Entra ID)", "Org-wide policy & RBAC", "Group subs by purpose",
             "Billing + quota boundary", "Same lifecycle · RBAC scope", "Tags · locks · diagnostics"]
    for (name, y), note in zip(levels, notes):
        d.text(30, y + 31, name, 16, 700, "navy", "start")
        d.text(975, y + 31, note, 15, 400, "body", "start")
    d.arrow([(212, 118), (212, 500)], "purple", sw=3)
    d.text(200, 310, "RBAC & Policy inherit downward", 14, 600, "purple", rot=-90)

    def node(cx, y, w, t, c, ts=16):
        d.box(cx - w / 2, y, w, 50, t, color=c, ts=ts)

    def link(px, py, cx, cy):
        mid = (py + cy) / 2
        d.line([(px, py), (px, mid), (cx, mid), (cx, cy)], "#8A8886", sw=2)

    d.box(235, 30, 700, 50, "Microsoft Entra tenant  ·  contoso.onmicrosoft.com", color="purple", ts=17)
    link(585, 80, 585, 115)
    node(585, 115, 230, "Tenant Root Group", "gold")
    for cx in (390, 760):
        link(585, 165, cx, 200)
    node(390, 200, 200, "mg-platform", "gold")
    node(760, 200, 200, "mg-workloads", "gold")
    link(390, 250, 390, 285)
    link(760, 250, 660, 285)
    link(760, 250, 855, 285)
    node(390, 285, 200, "sub-connectivity", "blue")
    node(660, 285, 165, "sub-prod", "blue")
    node(855, 285, 165, "sub-dev", "blue")
    for cx, t in ((390, "rg-hub-network"), (660, "rg-web-prod"), (855, "rg-web-dev")):
        link(cx, 335, cx, 370)
        node(cx, 370, 200 if cx == 390 else 165, t, "teal")
    for cx, t in ((390, "VNet · Firewall"), (660, "App Service · SQL"), (855, "VM · VNet · Storage")):
        link(cx, 420, cx, 455)
        node(cx, 455, 200 if cx == 390 else 175, t, "gray", ts=14)
    return d


def regions():
    d = D("01-fundamentals/regions-zones.svg", 1200, 510, "Region with three availability zones, replicating to its paired region")
    d.group(30, 30, 770, 420, "Region: East US", "blue")
    for i in range(3):
        x = 58 + i * 245
        d.rect(x, 70, 225, 250, "blue")
        d.text(x + 112, 102, f"Availability Zone {i + 1}", 18, 700, "blue")
        d.server(x + 80, 155, 1.0)
        d.server(x + 145, 155, 1.0)
        d.text(x + 112, 210, ["1+ datacenters", "own power, cooling,", "networking"], 14, 400, "body")
        d.vm(x + 112, 285, 0.8)
    d.box(58, 340, 715, 90, "Zone-redundant services span all three zones",
          ["ZRS storage · Standard Load Balancer · zone-redundant gateways & databases"], "teal", ts=17, ls=15)
    d.group(880, 30, 290, 420, "Paired region: West US", "gray")
    d.box(905, 80, 240, 340, "Secondary copy", ["GRS / GZRS storage", "replica", "", "Site Recovery", "failover target", "",
                                                 "Backup cross-region", "restore"], "gray", ts=18, ls=15)
    d.arrow([(803, 240), (877, 240)], "teal", "geo", sw=3, lpos=(840, 228))
    d.text(600, 488, "Zone = survive a datacenter failure  ·  Region pair = survive a regional disaster", 17, 600, "navy")
    return d


def cost():
    d = D("01-fundamentals/cost-management.svg", 1200, 520, "Cost management: see with cost analysis, control with budgets, optimize with Advisor")
    d.group(30, 30, 350, 450, "1 · See", "blue")
    d.box(55, 70, 300, 210, "Cost analysis", ["Group by tag, RG, service,", "location or meter", "Daily trend + forecast",
                                                "to month end"], "blue", ts=19)
    bars = [60, 95, 75, 130, 110]
    for i, h in enumerate(bars):
        d.rect(105 + i * 45, 440 - h, 30, h, "blue", solid=i == 3, rx=3)
    d.line([(90, 441), (330, 441)], "gray")
    d.text(205, 300, "Cost by tag: Env=Dev", 14, 600, "muted")

    d.group(420, 30, 360, 450, "2 · Control", "orange")
    d.box(445, 65, 310, 80, "Budget", ["$500 / month on sub-dev"], "orange", ts=19)
    d.arrow([(600, 145), (600, 172)], "orange")
    d.rect(445, 176, 310, 110, "orange")
    d.text(600, 204, "Alert thresholds", 19, 700, "orange")
    for i, p in enumerate(["50%", "80%", "100%", "110% forecast"]):
        d.pill([490, 560, 638, 0][i] if i < 3 else 600, 236 if i < 3 else 270, p, "orange", 14,
               w=None if i < 3 else 150)
    d.arrow([(600, 286), (600, 313)], "orange")
    d.box(445, 317, 310, 85, "Action group", ["email · SMS · Teams webhook · runbook"], "orange", ts=19)
    d.text(600, 440, ["Budgets only ALERT.", "They don't stop resources by themselves."], 15, 700, "red")

    d.group(820, 30, 350, 450, "3 · Optimize", "green")
    d.box(845, 70, 300, 390, "Azure Advisor · Cost", ["Right-size or shut down", "idle VMs", "", "Delete unattached disks",
                                                       "and public IPs", "", "Reservations & savings", "plans for steady load", "",
                                                       "Azure Hybrid Benefit for", "existing Windows/SQL licenses"], "green", ts=19)
    return d


def build():
    return [course_map(), cloud_models(), hierarchy(), regions(), cost()]
