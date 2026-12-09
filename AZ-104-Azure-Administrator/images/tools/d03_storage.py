from svgkit import D


def account():
    d = D("03-storage/storage-account.svg", 1200, 540, "A storage account contains Blob, Files, Queue and Table services plus account-level settings")
    d.group(30, 30, 1140, 290, "Storage account: stcontosodata  (StorageV2 · general-purpose v2)", "blue")
    svcs = [("Blob", ["Containers → blobs", "images · backups · logs", "static websites"], ".blob.core.windows.net", "blue"),
            ("Files", ["SMB / NFS file shares", "lift-and-shift", "shared drives"], ".file.core.windows.net", "teal"),
            ("Queues", ["Simple messages", "decouple app parts", ""], ".queue.core.windows.net", "purple"),
            ("Tables", ["NoSQL key/attribute", "cheap structured data", ""], ".table.core.windows.net", "gold")]
    for i, (t, ls, ep, c) in enumerate(svcs):
        x = 55 + i * 280
        d.rect(x, 65, 260, 235, c)
        d.text(x + 130, 100, t, 22, 700, c)
        d.text(x + 130, 132, ls, 15, 400, "body")
        d.rect(x + 12, 235, 236, 50, "gray", rx=6, fill="#FFFFFF")
        d.text(x + 130, 255, ["https://stcontosodata", ep], 13, 400, "muted", mono=True, lh=1.2)
    d.group(30, 355, 1140, 130, "Account-level settings (apply to everything inside)", "gray")
    sets = [("Performance", "Standard · Premium"), ("Redundancy", "LRS · ZRS · GRS · GZRS"),
            ("Networking", "Public · selected · private"), ("Encryption", "Always on · MS or CMK"),
            ("Data protection", "Soft delete · versions")]
    for i, (t, s) in enumerate(sets):
        d.box(50 + i * 225, 385, 210, 82, t, [s], "navy", ts=17, ls=14)
    d.text(600, 520, "Name: 3–24 lowercase letters and numbers, globally unique — it becomes part of every URL.", 16, 600, "blue")
    return d


def redundancy():
    d = D("03-storage/redundancy.svg", 1200, 560, "Storage redundancy options LRS, ZRS, GRS and GZRS compared")
    rows = [("LRS", "Locally redundant", "3 copies", "drive or rack failure", "lrs"),
            ("ZRS", "Zone redundant", "3 copies", "a zone (datacenter) outage", "zrs"),
            ("GRS", "Geo redundant", "6 copies", "a regional outage*", "grs"),
            ("GZRS", "Geo-zone redundant", "6 copies", "zone + regional outage*", "gzrs")]
    d.text(410, 26, "Primary region", 16, 700, "blue")
    d.text(770, 26, "Secondary (paired) region", 16, 700, "gray")
    for i, (code, name, copies, surv, kind) in enumerate(rows):
        y = 40 + i * 118
        d.box(30, y, 170, 100, code, [name], "navy", solid=True, ts=26, ls=14)
        d.rect(230, y, 360, 100, "blue", dash=True, fill="#FFFFFF")
        if kind in ("lrs", "grs"):
            d.rect(330, y + 12, 160, 76, "blue", rx=8)
            d.text(410, y + 30, "one datacenter", 12, 600, "blue")
            for k in range(3):
                d.cyl(370 + k * 40, y + 60, 22, 28, "blue")
        else:
            for z in range(3):
                d.rect(245 + z * 115, y + 12, 100, 76, "blue", rx=8)
                d.text(295 + z * 115, y + 30, f"zone {z + 1}", 12, 600, "blue")
                d.cyl(295 + z * 115, y + 60, 22, 28, "blue")
        if kind in ("grs", "gzrs"):
            d.arrow([(593, y + 50), (657, y + 50)], "gray", "async", sw=2.5, lpos=(625, y + 40), ls=12)
            d.rect(660, y, 220, 100, "gray", dash=True, fill="#FFFFFF")
            d.rect(690, y + 12, 160, 76, "gray", rx=8)
            d.text(770, y + 30, "one datacenter", 12, 600, "gray")
            for k in range(3):
                d.cyl(730 + k * 40, y + 60, 22, 28, "gray")
        d.text(910, y + 42, copies, 20, 700, "ink", "start")
        d.text(910, y + 70, "survives " + surv, 15, 400, "body", "start")
    d.text(600, 540, "* Read the secondary only with RA-GRS / RA-GZRS or after failover.  Archive tier: LRS, GRS, RA-GRS only.",
           15, 400, "muted")
    return d


def tiers():
    d = D("03-storage/access-tiers-lifecycle.svg", 1200, 530, "Blob access tiers hot, cool, cold, archive and a lifecycle management rule")
    tiers_ = [("Hot", "orange", ["Frequent access", "Online · milliseconds", "Highest storage cost"]),
              ("Cool", "blue", ["Infrequent access", "Keep ≥ 30 days", "Online · milliseconds"]),
              ("Cold", "navy", ["Rare access", "Keep ≥ 90 days", "Online · milliseconds"]),
              ("Archive", "gray", ["Keep ≥ 180 days", "OFFLINE: rehydrate first", "up to 15 h (standard)"])]
    for i, (t, c, ls) in enumerate(tiers_):
        d.box(30 + i * 290, 30, 270, 150, t, ls, c, ts=24, ls=15)
    d.arrow([(40, 215), (1160, 215)], "green", "Storage cost per GB goes DOWN  →", sw=3, lpos=(600, 205), ls=15)
    d.arrow([(40, 255), (1160, 255)], "red", "Read / access cost and latency go UP  →", sw=3, lpos=(600, 245), ls=15)
    d.group(30, 300, 1140, 205, "Lifecycle management rule — runs daily, no code", "teal")
    d.line([(90, 420), (1110, 420)], "teal", sw=4)
    stops = [("Day 0", "upload · Hot", "orange"), ("30 days", "→ Cool", "blue"), ("90 days", "→ Cold", "navy"),
             ("180 days", "→ Archive", "gray"), ("365 days", "→ Delete", "red")]
    for i, (a, b, c) in enumerate(stops):
        x = 120 + i * 240
        d.add(f'<circle cx="{x}" cy="420" r="11" fill="#FFFFFF" stroke="#00786B" stroke-width="4"/>')
        d.text(x, 372, a, 17, 700, "ink")
        d.pill(x, 462, b, c, 15, w=150)
    d.text(600, 345, "Condition: days since last modified (or last accessed, if access tracking is on)", 14, 400, "muted")
    return d


def access_ladder():
    d = D("03-storage/access-methods.svg", 1200, 500, "Ways to authorize storage access ranked from most to least preferred, plus the network layer")
    rungs = [("green", "Microsoft Entra ID + RBAC data roles", "Storage Blob Data Reader / Contributor · no secrets · auditable"),
             ("teal", "User delegation SAS", "SAS signed with Entra credentials · Blob · short expiry"),
             ("blue", "Service SAS + stored access policy", "One service · revoke by changing or deleting the policy"),
             ("gold", "Account SAS / ad-hoc service SAS", "Can't be revoked early, except by rotating the key"),
             ("red", "Account access key", "Full control of everything · rotate key1/key2 · keep in Key Vault")]
    for i, (c, t, s) in enumerate(rungs):
        y = 30 + i * 88
        d.rect(90, y, 640, 76, c)
        d.badge(122, y + 38, i + 1, c)
        d.text(150, y + 32, t, 19, 700, c, "start")
        d.text(150, y + 58, s, 15, 400, "body", "start")
    d.arrow([(50, 460), (50, 34)], "green", sw=4)
    d.text(38, 250, "PREFER", 16, 700, "green", rot=-90)
    d.group(770, 30, 400, 440, "+ Network layer (separate check)", "navy")
    nets = [("red", "All networks", "public endpoint open to internet"),
            ("gold", "Selected networks", "firewall: VNet rules + IP rules"),
            ("green", "Private endpoint only", "public network access disabled")]
    for i, (c, t, s) in enumerate(nets):
        d.box(795, 65 + i * 95, 350, 80, t, [s], c, ts=18, ls=14)
    d.text(970, 380, ["Identity decides WHO.", "Network decides FROM WHERE.", "A request must pass both."], 16, 700, "navy")
    return d


def data_protection():
    d = D("03-storage/data-protection.svg", 1200, 500, "Blob and file data protection: soft delete, versioning, snapshots and object replication")
    cards = [("Soft delete", "green", ["Deleted blobs / containers /", "file shares kept 1–365 days", "→ Undelete inside the window"]),
             ("Versioning", "blue", ["Every overwrite keeps", "the previous version", "→ Promote an older version"]),
             ("Snapshots", "teal", ["Read-only point-in-time copy", "Blob snapshots &", "Azure Files share snapshots"])]
    for i, (t, c, ls) in enumerate(cards):
        d.box(30 + i * 385, 30, 365, 165, t, ls, c, ts=22, ls=16)
    d.group(30, 240, 1140, 230, "Object replication (block blobs, asynchronous)", "purple")
    d.box(60, 280, 330, 160, "Source account", ["stapp-eastus", "container: uploads"], "purple", ts=19, ls=15)
    d.box(810, 280, 330, 160, "Destination account", ["stapp-westus", "container: uploads-replica"], "purple", ts=19, ls=15)
    d.arrow([(393, 360), (806, 360)], "purple", "copies new & changed blobs", sw=3, lpos=(600, 348))
    d.text(600, 405, ["Needs: blob versioning on BOTH accounts", "+ change feed on the source"], 15, 600, "body")
    return d


def files_identity():
    d = D("03-storage/azure-files-identity.svg", 1200, 470, "Azure Files identity-based access: share-level RBAC plus file-level Windows ACLs")
    d.box(30, 140, 210, 170, "Windows client", ["domain-joined", "net use Z: \\\\…\\share"], "gray", ts=18, ls=14)
    d.vm(135, 175, 0.9, "gray")
    d.arrow([(243, 225), (375, 225)], "blue", "SMB 3.x · TCP 445", sw=3, lpos=(309, 212), ls=13)
    d.group(380, 40, 430, 360, "Azure file share", "blue")
    d.box(400, 75, 390, 150, "1 · Share level (Azure RBAC)", ["Storage File Data SMB Share Reader",
                                                             "… SMB Share Contributor", "… SMB Share Elevated Contributor"],
          "blue", ts=17, ls=14)
    d.box(400, 245, 390, 130, "2 · Folder & file level", ["Windows ACLs (NTFS permissions)", "set with icacls / File Explorer"],
          "teal", ts=17, ls=14)
    d.box(860, 40, 310, 230, "Identity source (pick one)", ["On-prem AD DS", "(synced to Entra ID)", "",
                                                           "Microsoft Entra", "Domain Services", "",
                                                           "Microsoft Entra Kerberos", "(hybrid identities)"], "purple", ts=17, ls=14)
    d.arrow([(857, 155), (813, 155)], "purple", sw=2.5)
    d.box(860, 290, 310, 110, "Effective access", ["Most restrictive of", "share + file permissions"], "gold", ts=17, ls=14)
    d.text(600, 445, "Port 445 is often blocked by ISPs — on-prem users reach shares over VPN / ExpressRoute or Azure File Sync.",
           15, 400, "muted")
    return d


def build():
    return [account(), redundancy(), tiers(), access_ladder(), data_protection(), files_identity()]
