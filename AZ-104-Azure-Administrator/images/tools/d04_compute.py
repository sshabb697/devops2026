from svgkit import D


def decision():
    d = D("04-compute/compute-decision-tree.svg", 1200, 540, "Decision tree for choosing VM, App Service, containers or Functions")
    qs = [("Need full control of the OS?", "custom agents · legacy app · vendor appliance",
           "Virtual Machine / VM Scale Set", "you patch the OS", "navy"),
          ("Is it a web app or API from source code?", ".NET · Node · Java · Python · PHP",
           "App Service", "PaaS: deploy code, Azure runs it", "blue"),
          ("Already packaged as a container?", "image in Azure Container Registry",
           "Container Apps  or  ACI", "scale & revisions  /  quick simple runs", "teal"),
          ("Small event-driven code?", "timer · queue message · HTTP trigger",
           "Azure Functions", "pay per execution", "purple")]
    for i, (q, sub, a, asub, c) in enumerate(qs):
        y = 30 + i * 122
        d.box(30, y, 560, 92, q, [sub], "gold", ts=19, ls=14)
        d.arrow([(593, y + 46), (747, y + 46)], "green", "Yes", sw=3, lpos=(670, y + 36), ls=15)
        d.box(750, y, 420, 92, a, [asub], c, solid=True, ts=20, ls=14)
        if i < 3:
            d.arrow([(310, y + 94), (310, y + 120)], "gray", sw=3)
            d.text(330, y + 113, "No", 14, 700, "muted", "start")
    d.text(600, 525, "Need full Kubernetes control later?  →  AKS (beyond AZ-104).", 15, 400, "muted")
    return d


def vm_anatomy():
    d = D("04-compute/vm-anatomy.svg", 1200, 500, "Anatomy of an Azure virtual machine: size, image, disks, NIC, NSG and options")
    d.group(30, 40, 300, 320, "Managed disks", "teal")
    d.box(50, 75, 260, 75, "OS disk", ["C:\\  or  /dev/sda"], "teal", ts=17, ls=14)
    d.box(50, 165, 260, 75, "Data disk(s)", ["F:\\ … LUN 0, 1, 2"], "teal", ts=17, ls=14)
    d.box(50, 255, 260, 85, "Temp disk (local)", ["lost on stop/deallocate,", "resize or host move"], "red", ts=17, ls=14)
    d.group(390, 40, 420, 320, "Virtual machine: vm-web-01", "navy", dash=False)
    d.vm(600, 110, 1.4, "navy")
    d.box(410, 170, 185, 80, "Size", ["B2s · 2 vCPU · 4 GiB"], "navy", ts=17, ls=13)
    d.box(605, 170, 185, 80, "Image", ["Ubuntu 24.04 LTS"], "navy", ts=17, ls=13)
    d.box(410, 262, 185, 80, "Extensions", ["scripts · agents"], "navy", ts=17, ls=13)
    d.box(605, 262, 185, 80, "Managed identity", ["no secrets in code"], "navy", ts=17, ls=13)
    d.group(870, 40, 300, 320, "Networking", "blue")
    d.box(890, 75, 260, 70, "NIC", ["private IP 10.0.1.4"], "blue", ts=17, ls=14)
    d.box(890, 160, 260, 70, "Subnet + NSG", ["snet-app · nsg-app"], "blue", ts=17, ls=14)
    d.box(890, 245, 260, 95, "Public IP (optional)", ["Standard SKU · labs only", "prefer Bastion"], "blue", ts=17, ls=14, dash=True)
    d.arrow([(332, 200), (386, 200)], "teal", sw=3, both=True)
    d.arrow([(813, 200), (867, 200)], "blue", sw=3, both=True)
    opts = [("Encryption at host", "encrypts temp disk + caches"), ("Availability", "zone · set · scale set"),
            ("Resize", "may need restart"), ("Move", "RG · subscription · region")]
    for i, (t, s) in enumerate(opts):
        d.box(30 + i * 290, 395, 270, 80, t, [s], "gray", ts=17, ls=14)
    return d


def availability():
    d = D("04-compute/availability-sets-zones.svg", 1200, 520, "Availability sets spread VMs across fault and update domains; availability zones spread them across datacenters")
    d.group(30, 30, 560, 400, "Availability set — inside one datacenter", "gray")
    vms = [["VM1 · UD0", "VM4 · UD3"], ["VM2 · UD1"], ["VM3 · UD2"]]
    for i in range(3):
        x = 55 + i * 180
        d.rect(x, 70, 160, 290, "gray")
        d.text(x + 80, 100, f"Fault domain {i}", 17, 700, "gray")
        d.text(x + 80, 122, "rack: power + switch", 12, 400, "muted")
        for k, v in enumerate(vms[i]):
            d.vm(x + 80, 170 + k * 95, 0.8)
            d.text(x + 80, 215 + k * 95, v, 14, 600, "ink")
    d.text(310, 395, "SLA 99.95%", 22, 700, "navy")
    d.text(310, 420, "up to 3 fault domains · up to 20 update domains", 14, 400, "body")
    d.group(610, 30, 560, 400, "Availability zones — separate datacenters", "blue")
    for i in range(3):
        x = 635 + i * 180
        d.rect(x, 70, 160, 290, "blue")
        d.text(x + 80, 100, f"Zone {i + 1}", 17, 700, "blue")
        d.server(x + 80, 160, 0.9, "blue")
        d.vm(x + 80, 255, 0.9)
        d.text(x + 80, 305, f"VM{i + 1}", 14, 600, "ink")
    d.text(890, 395, "SLA 99.99%", 22, 700, "navy")
    d.text(890, 420, "survives a whole datacenter outage", 14, 400, "body")
    d.text(600, 475, "Single VM with Premium SSD / Ultra disks: 99.9%.  Prefer zones where the region supports them.", 16, 600, "muted")
    d.text(600, 502, "Update domain = rebooted together during planned maintenance · Fault domain = shares power & network", 14, 400, "muted")
    return d


def vmss():
    d = D("04-compute/vm-scale-set.svg", 1200, 470, "VM Scale Set behind a load balancer with an autoscale profile")
    d.globe(70, 200, 32)
    d.text(70, 255, "users", 15, 600, "muted")
    d.arrow([(105, 200), (155, 200)], "blue", sw=3)
    d.box(160, 150, 170, 100, "Load balancer", ["or App Gateway"], "blue", ts=17, ls=14)
    d.arrow([(333, 200), (393, 200)], "blue", sw=3)
    d.group(400, 40, 440, 330, "vmss-web  (Flexible · zones 1·2·3)", "navy")
    for k in range(6):
        cx = 480 + (k % 3) * 140
        cy = 120 + (k // 3) * 130
        new = k >= 3
        d.rect(cx - 55, cy - 40, 110, 95, "navy", dash=new, fill="#FFFFFF" if new else None)
        d.vm(cx, cy, 0.8, "gray" if new else "navy")
        d.text(cx, cy + 42, f"instance {k}" if not new else "added", 13, 600, "muted" if new else "ink")
    d.text(620, 352, "Identical VMs from one model · spread across zones", 14, 600, "navy")
    d.box(890, 40, 280, 330, "Autoscale profile", ["Min 2 · Max 10 · Default 2", "",
                                                    "Scale OUT: CPU > 70%", "for 10 min → +1 instance", "",
                                                    "Scale IN: CPU < 30%", "for 10 min → −1 instance", "",
                                                    "Cool-down 5 min", "or schedule-based"], "gold", ts=19, ls=14)
    d.arrow([(887, 205), (843, 205)], "gold", sw=3)
    d.text(600, 420, "Orchestration mode is fixed at creation:  Flexible (recommended, up to 1,000 VMs, mixed sizes)  ·  Uniform (identical instances)",
           15, 400, "muted")
    return d


def app_service_plan():
    d = D("04-compute/app-service-plan.svg", 1200, 500, "App Service plan hosts apps on shared instances; scale up versus scale out; pricing tiers")
    d.group(30, 40, 700, 330, "App Service plan: asp-web  (Linux · P1v3 · 3 instances)", "blue")
    for i in range(3):
        x = 60 + i * 220
        d.rect(x, 80, 200, 220, "blue")
        d.server(x + 100, 125, 1.0, "blue")
        d.text(x + 100, 175, f"instance {i + 1}", 15, 600, "blue")
        d.pill(x + 100, 215, "app-web", "blue", 14, w=150)
        d.pill(x + 100, 260, "app-api", "teal", 14, w=150)
    d.text(380, 345, "All apps in a plan run on all its instances — and share its cost", 15, 600, "blue")
    d.box(770, 40, 400, 150, "Scale UP = bigger tier", ["B1 → S1 → P1v3", "more CPU / RAM per instance", "unlocks features (slots, autoscale)"],
          "navy", ts=19, ls=14)
    d.box(770, 220, 400, 150, "Scale OUT = more instances", ["manual instance count", "rule-based autoscale (Standard +)",
                                                             "automatic scaling (Premium v2/v3)"], "teal", ts=19, ls=14)
    tiers = [("Free / Shared", "learning · no SLA", "gray"), ("Basic", "dedicated · manual scale", "blue"),
             ("Standard", "autoscale · slots", "teal"), ("Premium v3", "more scale & slots", "navy"),
             ("Isolated v2", "single-tenant ASE", "purple")]
    for i, (t, s, c) in enumerate(tiers):
        d.box(30 + i * 230, 400, 215, 80, t, [s], c, solid=True, ts=17, ls=13)
    return d


def slots_networking():
    d = D("04-compute/app-service-slots-networking.svg", 1200, 500, "App Service deployment slots swap and domain, TLS, networking and backup settings")
    d.group(30, 40, 560, 430, "Deployment slots (Standard tier and above)", "teal")
    d.box(60, 80, 500, 90, "production slot  ·  v1", ["app-web.azurewebsites.net"], "teal", solid=True, ts=19, ls=14)
    d.box(60, 240, 500, 90, "staging slot  ·  v2", ["app-web-staging.azurewebsites.net"], "teal", ts=19, ls=14)
    d.arrow([(310, 237), (310, 173)], "teal", "SWAP  (warm-up, no downtime)", both=True, sw=3.5, lpos=(310, 212), ls=15)
    steps = ["1  Deploy v2 to staging", "2  Test it there", "3  Swap", "4  Broken? swap back"]
    for i, s in enumerate(steps):
        d.text(80 + (i % 2) * 250, 370 + (i // 2) * 30, s, 15, 600, "ink", "start")
    d.text(310, 450, "Settings marked 'deployment slot setting' stay with the slot", 14, 400, "muted")
    d.group(620, 40, 550, 430, "Domains, TLS, networking, backup", "blue")
    items = [("Custom domain", "CNAME www → app-web.azurewebsites.net + TXT asuid"),
             ("TLS / HTTPS", "free managed cert or Key Vault cert · HTTPS only"),
             ("Inbound", "access restrictions · private endpoint"),
             ("Outbound", "VNet integration → reach private resources"),
             ("Backup", "Basic tier +: hourly automatic, 30-day retention")]
    for i, (t, s) in enumerate(items):
        y = 70 + i * 78
        d.text(645, y + 26, t, 17, 700, "blue", "start")
        d.text(645, y + 50, s, 14, 400, "body", "start")
        if i < 4:
            d.line([(645, y + 68), (1145, y + 68)], "#D2D0CE", sw=1)
    return d


def containers():
    d = D("04-compute/containers-acr-aci-aca.svg", 1200, 490, "Container flow: build, push to Azure Container Registry, run on ACI or Container Apps")
    d.box(30, 165, 170, 130, "Developer", ["Dockerfile", "docker build"], "gray", ts=18, ls=14)
    d.arrow([(203, 230), (283, 230)], "gray", "push", sw=3, lpos=(243, 218))
    d.box(288, 140, 270, 180, "Azure Container Registry", ["crcontoso.azurecr.io", "private images", "",
                                                           "Basic · Standard · Premium", "(geo-replication: Premium)"],
          "navy", ts=17, ls=14)
    d.arrow([(561, 200), (600, 200), (600, 120), (672, 120)], "blue", "pull", sw=3, lpos=(625, 160))
    d.arrow([(561, 260), (600, 260), (600, 340), (672, 340)], "teal", sw=3)
    d.box(675, 30, 495, 180, "Azure Container Instances (ACI)", ["Container group · start in seconds",
                                                                  "You pick fixed CPU + memory", "Per-second billing · no built-in autoscale",
                                                                  "Good for: jobs, tasks, quick tests"], "blue", ts=19, ls=15)
    d.box(675, 240, 495, 200, "Azure Container Apps", ["Environment + revisions + built-in HTTPS ingress",
                                                       "Scale rules: HTTP, CPU, queue length (KEDA)",
                                                       "Min / max replicas · scale to zero",
                                                       "Good for: APIs, microservices, workers"], "teal", ts=19, ls=15)
    d.text(600, 475, "Pull images with a managed identity + AcrPull role — not the registry admin user.", 15, 600, "muted")
    return d


def arm_bicep():
    d = D("04-compute/arm-bicep-flow.svg", 1200, 510, "Bicep compiles to an ARM JSON template that Azure Resource Manager deploys")
    d.group(30, 40, 530, 260, "main.bicep  — what you write", "teal", dash=False)
    bicep = ["param location string = resourceGroup().location", "param name string", "",
             "resource st 'Microsoft.Storage/storageAccounts@2023-05-01' = {",
             "  name: name", "  location: location", "  sku: { name: 'Standard_LRS' }", "  kind: 'StorageV2'", "}"]
    d.text(50, 82, bicep, 12.5, 400, "ink", "start", mono=True, lh=1.45)
    d.group(640, 40, 530, 260, "azuredeploy.json  — what ARM runs", "navy", dash=False)
    arm = ['{', '  "parameters": { "name": { "type": "string" } },', '  "resources": [{',
           '    "type": "Microsoft.Storage/storageAccounts",', '    "apiVersion": "2023-05-01",',
           "    \"name\": \"[parameters('name')]\",", '    "sku": { "name": "Standard_LRS" },', '    "kind": "StorageV2"', '  }]  }']
    d.text(660, 82, arm, 12.5, 400, "ink", "start", mono=True, lh=1.45)
    d.arrow([(563, 140), (636, 140)], "teal", "build", sw=3, lpos=(600, 128))
    d.arrow([(636, 210), (563, 210)], "navy", "decompile", sw=3, lpos=(600, 198))
    d.box(30, 335, 360, 150, "Deploy", ["az deployment group create \\", "  -g rg-lab -f main.bicep", "",
                                        "az deployment group what-if …"], "gray", ts=18, ls=13, mono=True)
    d.arrow([(393, 410), (417, 410)], "gray", sw=3)
    d.box(420, 335, 360, 150, "Azure Resource Manager", ["validates, then creates / updates", "Incremental mode (default)",
                                                         "Complete mode deletes extras", "Scopes: RG · sub · MG · tenant"],
          "navy", solid=True, ts=18, ls=14)
    d.arrow([(783, 410), (807, 410)], "gray", sw=3)
    d.box(810, 335, 360, 150, "Reverse direction", ["Portal → Export template (JSON)", "az bicep decompile --file x.json",
                                                    "→ clean up, parameterize, reuse"], "teal", ts=18, ls=14)
    return d


def build():
    return [decision(), vm_anatomy(), availability(), vmss(), app_service_plan(), slots_networking(), containers(), arm_bicep()]
