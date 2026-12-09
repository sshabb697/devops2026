from svgkit import D


def vnet():
    d = D("05-networking/vnet-subnets.svg", 1200, 520, "Virtual network with app, data, Bastion and gateway subnets")
    d.group(30, 30, 820, 460, "VNet  vnet-app  ·  10.0.0.0/16  ·  East US", "blue")
    subs = [(60, 70, "snet-app  ·  10.0.1.0/24", "teal"), (450, 70, "snet-data  ·  10.0.2.0/24", "teal"),
            (60, 285, "AzureBastionSubnet  ·  10.0.3.0/26", "purple"), (450, 285, "GatewaySubnet  ·  10.0.255.0/27", "gold")]
    for x, y, t, c in subs:
        d.group(x, y + 10, 370, 180, t, c, ls=14)
    d.vm(160, 155, 1.0)
    d.text(160, 205, ["vm-web-01", "10.0.1.4"], 14, 600, "ink")
    d.pill(330, 130, "nsg-app", "red", 14)
    d.text(330, 165, "NSG on subnet", 12, 400, "muted")
    d.cyl(560, 160, 30, 38, "teal")
    d.text(560, 205, ["private endpoint", "→ storage · 10.0.2.4"], 14, 600, "ink")
    d.lock(720, 160, 1.1, "teal")
    d.box(90, 340, 310, 110, "Azure Bastion", ["browser RDP / SSH", "size /26 or larger"], "purple", ts=17, ls=14)
    d.box(480, 340, 310, 110, "VPN / ExpressRoute gateway", ["hybrid connectivity", "size /27 or larger"], "gold", ts=17, ls=14)
    d.box(880, 30, 290, 460, "Rules of thumb", ["Azure reserves 5 IPs per subnet:", "first 4 + last (broadcast)", "/24 → 251 usable",
                                                 "", "Plan ranges that never overlap", "(peering & VPN need it)", "",
                                                 "Some subnets need exact names:", "AzureBastionSubnet,", "GatewaySubnet, AzureFirewallSubnet",
                                                 "", "New VNets: subnets are private", "by default → add NAT gateway", "for outbound internet"],
          "navy", ts=19, ls=14, valign="top")
    return d


def nsg():
    d = D("05-networking/nsg-processing.svg", 1200, 520, "How NSG rules are evaluated: subnet and NIC NSGs, priorities and default rules")
    d.globe(80, 95, 32)
    d.text(80, 150, "Internet", 14, 600, "muted")
    d.box(240, 50, 230, 90, "Subnet NSG", ["nsg-app"], "red", ts=18, ls=14)
    d.box(560, 50, 230, 90, "NIC NSG", ["optional"], "red", ts=18, ls=14)
    d.box(880, 50, 160, 90, "VM", ["10.0.1.4"], "blue", ts=18, ls=14)
    d.arrow([(115, 80), (236, 80)], "green", "inbound", sw=3, lpos=(176, 70), ls=13)
    d.arrow([(473, 80), (556, 80)], "green", sw=3)
    d.arrow([(793, 80), (876, 80)], "green", sw=3)
    d.arrow([(876, 115), (793, 115)], "orange", sw=3)
    d.arrow([(556, 115), (473, 115)], "orange", sw=3)
    d.arrow([(236, 115), (115, 115)], "orange", "outbound", sw=3, lpos=(176, 136), ls=13)
    d.text(1060, 85, ["Traffic must be", "allowed by BOTH"], 14, 700, "navy", "start")
    d.text(600, 185, "Inbound: subnet NSG first, then NIC NSG  ·  Outbound: NIC NSG first, then subnet NSG", 15, 600, "body")
    cols = [(30, 95, "Priority"), (125, 300, "Name"), (425, 90, "Port"), (515, 190, "Source"), (705, 95, "Action")]
    rows = [("100", "Allow-HTTPS", "443", "Internet", "Allow", "green"),
            ("110", "Allow-SSH-from-Bastion", "22", "10.0.3.0/26", "Allow", "green"),
            ("200", "Deny-SSH-Any", "22", "Any", "Deny", "red"),
            ("65000", "AllowVnetInBound", "Any", "VirtualNetwork", "Allow", "gray"),
            ("65001", "AllowAzureLoadBalancerInBound", "Any", "AzureLoadBalancer", "Allow", "gray"),
            ("65500", "DenyAllInBound", "Any", "Any", "Deny", "gray")]
    y0 = 215
    d.rect(30, y0, 770, 34, "navy", solid=True, rx=6)
    for x, w, t in cols:
        d.text(x + 10, y0 + 23, t, 15, 700, "white", "start")
    for i, r in enumerate(rows):
        y = y0 + 38 + i * 40
        default = i >= 3
        d.rect(30, y, 770, 36, "gray" if default else "blue", rx=6)
        vals = r[:5]
        for (x, w, _), v in zip(cols, vals):
            if v in ("Allow", "Deny"):
                d.pill(x + 45, y + 18, v, "green" if v == "Allow" else "red", 13, w=72)
            else:
                d.text(x + 10, y + 24, v, 13 if len(v) > 22 else 14, 600 if x == 30 else 400,
                       "muted" if default else "ink", "start", mono=(x in (30, 425)))
    d.text(415, 512, "grey rows = default rules (can't delete — override them with lower numbers)", 13, 400, "muted")
    d.box(830, 215, 340, 280, "How it decides", ["Lowest priority number first", "First match wins → stop", "",
                                                  "Your rules: 100 – 4096", "", "Use service tags (Internet,", "VirtualNetwork) and ASGs",
                                                  "(asg-web) instead of IPs"], "gold", ts=19, ls=15)
    return d


def peering():
    d = D("05-networking/hub-spoke-peering.svg", 1200, 490, "Hub and spoke VNet peering is not transitive between spokes")
    d.box(430, 40, 340, 170, "vnet-hub  ·  10.0.0.0/16", ["Azure Firewall / NVA", "Bastion · VPN gateway", "shared DNS"], "navy", ts=19, ls=15)
    d.box(40, 290, 330, 150, "vnet-spoke-a", ["10.1.0.0/16", "app A"], "blue", ts=19, ls=15)
    d.box(830, 290, 330, 150, "vnet-spoke-b", ["10.2.0.0/16", "app B"], "blue", ts=19, ls=15)
    d.arrow([(260, 286), (470, 214)], "green", both=True, sw=4)
    d.arrow([(940, 286), (730, 214)], "green", both=True, sw=4)
    d.text(330, 270, "peering", 16, 700, "green", halo=True)
    d.text(870, 270, "peering", 16, 700, "green", halo=True)
    d.arrow([(374, 380), (826, 380)], "red", dash=True, both=True, sw=3)
    d.cross(600, 380, r=18)
    d.text(600, 425, ["No transit by default:", "A cannot reach B through the hub"], 16, 700, "red")
    d.box(30, 40, 370, 175, "Fix A ↔ B", ["1  Peer A ↔ B directly", "2  UDRs → hub firewall / NVA", "3  Azure Virtual WAN"],
          "teal", ts=19, ls=15)
    d.box(800, 40, 370, 175, "Peering facts", ["Private, over the Azure backbone", "Works across regions (global)",
                                               "Address spaces must not overlap", "A link is created on each side",
                                               "Gateway transit: share hub VPN"], "gold", ts=19, ls=15)
    return d


def private_access():
    d = D("05-networking/private-endpoint-vs-service-endpoint.svg", 1200, 560, "Reaching PaaS: public endpoint, service endpoint and private endpoint compared")
    cols = [("1 · Public endpoint + firewall", "gray"), ("2 · Service endpoint", "gold"), ("3 · Private endpoint", "green")]
    for i, (t, c) in enumerate(cols):
        x = 30 + i * 390
        d.group(x, 30, 370, 430, t, c)
        d.box(x + 60, 70, 250, 90, "Storage account", ["public IP 20.x.x.x" if i < 2 else "public access: disabled"],
              "blue", ts=17, ls=14)
        d.group(x + 25, 270, 320, 170, "vnet-app / snet-app", "blue", ls=13)
        d.vm(x + 95, 350, 0.9)
        d.text(x + 95, 395, "VM", 14, 600, "ink")
    x = 30
    d.arrow([(x + 95, 325), (x + 95, 240), (x + 150, 163)], "gray", "via internet", sw=3, lpos=(x + 160, 240))
    d.text(x + 260, 220, ["firewall: allow", "selected IPs"], 13, 600, "gray")
    x = 420
    d.arrow([(x + 95, 325), (x + 150, 163)], "gold", "Azure backbone", sw=3, lpos=(x + 190, 245))
    d.text(x + 270, 200, ["firewall: allow", "snet-app"], 13, 600, "gold")
    x = 810
    d.cyl(x + 235, 350, 26, 32, "green")
    d.text(x + 235, 395, ["PE NIC", "10.0.2.4"], 13, 600, "green")
    d.arrow([(x + 130, 350), (x + 216, 350)], "green", sw=3)
    d.arrow([(x + 235, 330), (x + 235, 163)], "green", "Private Link", sw=3, lpos=(x + 290, 250))
    d.box(x + 10, 175, 180, 70, "Private DNS zone", ["privatelink.blob…", "→ 10.0.2.4"], "purple", ts=13, ls=12)
    capt = ["Simple · traffic still on the internet", "Free · per subnet · PaaS keeps public IP",
            "Private IP in your VNet · works from peered VNets & on-prem · needs DNS"]
    for i, cpt in enumerate(capt):
        d.text(215 + i * 390, 490, cpt if i < 2 else ["Private IP in your VNet · reachable from", "peered VNets & on-prem · needs DNS"],
               14, 600, "body")
    return d


def dns():
    d = D("05-networking/azure-dns.svg", 1200, 480, "Azure DNS public zones versus Azure Private DNS zones")
    d.group(30, 30, 560, 410, "Azure DNS — public zone", "blue")
    d.box(55, 70, 200, 80, "Domain registrar", ["contoso.com"], "gray", ts=16, ls=14)
    d.arrow([(258, 110), (318, 110)], "blue", "NS", sw=3, lpos=(288, 100), ls=13)
    d.box(320, 60, 245, 100, "Zone: contoso.com", ["NS records point the", "domain to Azure DNS"], "blue", ts=16, ls=13)
    recs = [("www", "CNAME", "app-web.azurewebsites.net"), ("@", "A", "20.50.10.4"), ("asuid.www", "TXT", "verification id"),
            ("@", "MX", "mail provider")]
    for i, (n, t, v) in enumerate(recs):
        y = 190 + i * 42
        d.rect(55, y, 510, 34, "blue", rx=6)
        d.text(70, y + 23, n, 14, 600, "ink", "start", mono=True)
        d.text(190, y + 23, t, 14, 700, "blue", "start", mono=True)
        d.text(270, y + 23, v, 14, 400, "body", "start", mono=True)
    d.text(310, 380, "Anyone on the internet can resolve these names", 15, 600, "blue")
    d.group(620, 30, 550, 410, "Azure Private DNS zone", "purple")
    d.box(645, 60, 500, 90, "Zone: privatelink.blob.core.windows.net", ["or your own: corp.internal"], "purple", ts=16, ls=14)
    precs = [("stcontosodata", "A", "10.0.2.4"), ("vm-web-01", "A", "10.0.1.4  (auto-registered)")]
    for i, (n, t, v) in enumerate(precs):
        y = 170 + i * 42
        d.rect(645, y, 500, 34, "purple", rx=6)
        d.text(660, y + 23, n, 14, 600, "ink", "start", mono=True)
        d.text(820, y + 23, t, 14, 700, "purple", "start", mono=True)
        d.text(870, y + 23, v, 14, 400, "body", "start", mono=True)
    d.box(645, 275, 240, 95, "VNet link", ["vnet-app", "auto-registration ON"], "purple", ts=16, ls=13)
    d.box(905, 275, 240, 95, "VNet link", ["vnet-hub", "resolution only"], "purple", ts=16, ls=13)
    d.text(895, 400, "Only linked VNets can resolve these names", 15, 600, "purple")
    d.text(600, 468, "Azure-provided DNS (168.63.129.16) is the default · custom DNS servers are set per VNet", 15, 400, "muted")
    return d


def lb_matrix():
    d = D("05-networking/load-balancing-options.svg", 1200, 490, "Choosing a load balancer: global or regional, HTTP or any TCP/UDP")
    d.rect(230, 30, 460, 54, "navy", solid=True)
    d.text(460, 64, "Web traffic  ·  HTTP(S), Layer 7", 18, 700, "white")
    d.rect(710, 30, 460, 54, "navy", solid=True)
    d.text(940, 64, "Any TCP / UDP  ·  Layer 4", 18, 700, "white")
    d.box(30, 100, 180, 160, "Global", ["many regions"], "gray", ts=20, ls=14)
    d.box(30, 280, 180, 160, "Regional", ["one region"], "gray", ts=20, ls=14)
    cells = [(230, 100, "Azure Front Door", ["global HTTP entry point", "CDN caching + WAF", "path routing across regions"], "purple"),
             (710, 100, "Traffic Manager", ["DNS-based routing", "priority · weighted ·", "performance · geographic"], "gold"),
             (230, 280, "Application Gateway", ["URL path / host routing", "TLS offload · WAF", "cookie affinity"], "teal"),
             (710, 280, "Azure Load Balancer", ["public or internal", "health probes · very fast", "VMs & scale sets"], "blue")]
    for x, y, t, ls, c in cells:
        d.box(x, y, 460, 160, t, ls, c, ts=21, ls=15)
    d.text(600, 478, "AZ-104 focus: configure Azure Load Balancer (public & internal) and troubleshoot it.", 15, 600, "muted")
    return d


def lb_anatomy():
    d = D("05-networking/load-balancer-anatomy.svg", 1200, 520, "Azure Load Balancer components and a troubleshooting checklist")
    d.globe(60, 150, 30)
    d.text(60, 200, "clients", 14, 600, "muted")
    d.arrow([(93, 150), (143, 150)], "blue", sw=3)
    d.group(150, 40, 600, 230, "lb-web  (Standard SKU)", "blue")
    d.box(170, 90, 170, 120, "Frontend IP", ["public 20.x.x.x", "or internal", "10.0.1.100"], "blue", ts=16, ls=13)
    d.arrow([(343, 150), (373, 150)], "blue", sw=3)
    d.box(376, 70, 170, 80, "LB rule", ["TCP 80 → 80"], "navy", ts=16, ls=13)
    d.box(376, 165, 170, 80, "Health probe", ["HTTP /health · 5 s"], "orange", ts=16, ls=13)
    d.arrow([(549, 110), (575, 110)], "blue", sw=3)
    d.box(578, 70, 155, 175, "Backend pool", ["NICs / IPs in", "ONE VNet"], "teal", ts=16, ls=13)
    d.arrow([(753, 150), (797, 150)], "blue", sw=3)
    for i in range(3):
        y = 50 + i * 75
        bad = i == 2
        d.rect(800, y, 370, 62, "red" if bad else "teal")
        d.vm(840, y + 33, 0.6, "red" if bad else "teal")
        d.text(880, y + 27, f"vm-web-0{i + 1}", 15, 700, "ink", "start")
        d.text(880, y + 48, "probe failing → gets no traffic" if bad else "healthy", 13, 400, "red" if bad else "body", "start")
        if bad:
            d.cross(1140, y + 31, r=14)
        else:
            d.check(1140, y + 31, r=14)
    d.group(30, 300, 1140, 195, "LB 'not working'? Check in this order", "orange")
    checks = ["1  Health probe status metric (are backends healthy?)", "2  App actually listening on the backend port",
              "3  NSG allows client traffic AND the AzureLoadBalancer tag", "4  Standard SKU is closed by default — NSG must allow",
              "5  Internal LB: test from inside the VNet / peered VNet", "6  Outbound needs NAT gateway or outbound rules"]
    for i, c in enumerate(checks):
        d.text(60 + (i % 2) * 560, 350 + (i // 2) * 48, c, 15, 600, "ink", "start")
    return d


def udr():
    d = D("05-networking/user-defined-routes.svg", 1200, 470, "User-defined route sends subnet traffic through Azure Firewall")
    d.group(30, 30, 680, 410, "vnet-hub-spoke", "blue")
    d.group(55, 70, 300, 200, "snet-app", "teal", ls=13)
    d.vm(205, 150, 1.0)
    d.text(205, 200, "vm-web-01", 14, 600, "ink")
    d.group(410, 70, 275, 200, "AzureFirewallSubnet", "red", ls=13)
    d.box(435, 110, 225, 110, "Azure Firewall", ["private IP 10.0.0.4", "inspect + allow/deny"], "red", ts=17, ls=13)
    d.arrow([(240, 150), (431, 150)], "green", "all traffic", sw=3, lpos=(335, 140))
    d.globe(940, 150, 34)
    d.text(940, 205, "Internet", 15, 600, "muted")
    d.arrow([(663, 150), (902, 150)], "green", sw=3)
    d.box(55, 290, 630, 140, "Route table rt-app  (associated to snet-app)", [], "navy", ts=17, valign="top")
    rows = [("0.0.0.0/0", "Virtual appliance", "10.0.0.4"), ("10.2.0.0/16", "Virtual appliance", "10.0.0.4")]
    for i, (p, h, n) in enumerate(rows):
        y = 340 + i * 40
        d.rect(75, y, 590, 32, "gray", rx=6, fill="#FFFFFF")
        d.text(90, y + 22, p, 14, 600, "ink", "start", mono=True)
        d.text(260, y + 22, h, 14, 400, "body", "start")
        d.text(500, y + 22, n, 14, 600, "ink", "start", mono=True)
    d.box(760, 240, 410, 200, "How Azure picks a route", ["1  Longest prefix wins (/24 beats /16)",
                                                          "2  Same prefix: UDR > BGP > system", "Next hops: Virtual appliance · VNet gateway",
                                                          "· VNet · Internet · None (drop)", "Check: NIC → Effective routes",
                                                          "or Network Watcher → Next hop"], "gold", ts=18, ls=14)
    return d


def bastion():
    d = D("05-networking/azure-bastion.svg", 1200, 420, "Azure Bastion gives browser RDP/SSH to VMs that have no public IP")
    d.person(80, 170, 1.6, "navy")
    d.text(80, 235, ["Admin", "browser"], 15, 600, "ink")
    d.arrow([(125, 170), (275, 170)], "blue", "HTTPS 443", sw=3, lpos=(200, 158))
    d.group(280, 40, 890, 290, "vnet-app", "blue")
    d.group(305, 80, 270, 220, "AzureBastionSubnet (/26+)", "purple", ls=13)
    d.box(330, 120, 220, 150, "Azure Bastion", ["has its own", "public IP", "portal: Connect → Bastion"], "purple", ts=18, ls=13)
    d.group(650, 80, 495, 220, "snet-app  (no public IPs)", "teal", ls=13)
    for i in range(2):
        x = 760 + i * 220
        d.vm(x, 170, 1.0)
        d.text(x, 220, [f"vm-web-0{i + 1}", f"10.0.1.{4 + i}"], 14, 600, "ink")
    d.arrow([(553, 190), (720, 190)], "teal", "RDP 3389 / SSH 22", sw=3, lpos=(636, 178), ls=13)
    d.text(600, 370, "No public IP on VMs · no 3389/22 open to the internet · NSG on snet-app allows 22/3389 only from AzureBastionSubnet",
           15, 600, "body")
    return d


def hybrid_outbound():
    d = D("05-networking/hybrid-and-outbound.svg", 1200, 490, "Hybrid connectivity with VPN or ExpressRoute and explicit outbound internet with NAT gateway")
    d.group(30, 30, 680, 430, "Hybrid: on-premises ↔ Azure", "navy")
    d.box(55, 120, 170, 200, "On-prem", ["datacenter", "10.100.0.0/16"], "gray", ts=18, ls=14)
    d.server(140, 270, 1.0, "gray")
    d.box(480, 120, 205, 200, "Azure VNet", ["GatewaySubnet", "VPN or ER gateway"], "blue", ts=18, ls=14)
    d.arrow([(228, 150), (476, 150)], "teal", both=True, sw=3)
    d.text(352, 120, ["Site-to-site VPN", "IPsec over the internet"], 14, 700, "teal")
    d.arrow([(228, 290), (476, 290)], "purple", both=True, sw=5)
    d.text(352, 320, ["ExpressRoute", "private circuit via provider"], 14, 700, "purple")
    d.text(370, 395, ["Point-to-site VPN: single laptops → Azure", "ExpressRoute: no internet, higher bandwidth & SLA"],
           14, 400, "body")
    d.group(740, 30, 430, 430, "Outbound internet from private subnets", "green")
    d.vm(820, 160, 1.0)
    d.text(820, 210, "VM", 14, 600, "ink")
    d.box(900, 110, 160, 100, "NAT gateway", ["static public IP"], "green", ts=16, ls=13)
    d.arrow([(853, 160), (896, 160)], "green", sw=3)
    d.globe(1120, 160, 26)
    d.arrow([(1063, 160), (1091, 160)], "green", sw=3)
    d.text(955, 270, ["New VNets: subnets private by default", "(API versions after 31 Mar 2026).", "",
                      "Explicit outbound options:", "NAT gateway (recommended)", "LB outbound rules · public IP on NIC",
                      "Azure Firewall via UDR"], 14, 400, "body")
    return d


def build():
    return [vnet(), nsg(), peering(), private_access(), dns(), lb_matrix(), lb_anatomy(), udr(), bastion(), hybrid_outbound()]
