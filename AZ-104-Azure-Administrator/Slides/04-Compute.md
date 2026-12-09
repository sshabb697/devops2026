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
footer: Azure Administrator (AZ-104) | 04 Compute
---

# Module 04
## Compute — where apps run

Pick the right host, deploy it, and access it safely

---

# The question you’ll hear often

> “We have a .NET / Node / Java app — where do we put it?”

| If you need… | Start with… |
|--------------|-------------|
| Fastest path, managed platform | **App Service** |
| Full OS / custom agents / legacy | **Virtual Machine** |
| Same app, many instances | **VM Scale Set** or App Service scale-out |
| Small container job | **Container Instances / Container Apps** |
| Store images | **Azure Container Registry** |

---

# Decision guide (teach this hard)

![center w:1080 Decision tree: VM, App Service, containers or Functions](../images/04-compute/compute-decision-tree.svg)

---

# Virtual Machines — anatomy

![center w:1100 VM size, image, disks, NIC, NSG and options](../images/04-compute/vm-anatomy.svg)

---

# VM daily tasks

You manage: patching, agents, IIS/nginx, disks, backups of the OS.

| Task | Notes |
|------|-------|
| **Resize** | Pick a new size; may need restart, or **deallocate** if the size isn't on the current hardware |
| **Stop vs deallocate** | *Stop* inside the OS still bills compute; **Stop (deallocate)** in Azure stops compute billing |
| **Add a data disk** | Attach → initialize/format in the OS → mount |
| **Snapshot** | Before risky changes; incremental snapshots are cheap |
| **Encryption at host** | Register `EncryptionAtHost` feature on the subscription → enable on a deallocated VM |

---

# Managed disk types

| Disk | Use it for |
|------|-----------|
| **Ultra Disk** | Top IOPS/latency (SAP HANA, top-tier DBs); tune performance live |
| **Premium SSD v2** | Production DBs needing tunable IOPS without Ultra cost |
| **Premium SSD** | Production VMs; needed for the 99.9% single-VM SLA |
| **Standard SSD** | Web servers, light apps, dev/test |
| **Standard HDD** | Backups, non-critical, infrequent access |

- Disks can be **resized up** (not down); change type when the VM is deallocated
- Server-side encryption is always on; Azure Disk Encryption / encryption at host add more layers

---

# Moving a VM

| Move to… | How |
|----------|-----|
| Another **resource group** | Portal → Move (VM + NIC + disks + IP together) |
| Another **subscription** | Portal → Move to another subscription (same tenant) |
| Another **region** | **Azure Resource Mover**, or Site Recovery, or snapshot + redeploy |

Resource IDs change on every move → update scripts, alerts, backup and role assignments.

---

# Availability sets vs availability zones

![center w:1100 Availability sets spread VMs over fault and update domains; zones spread them over datacenters](../images/04-compute/availability-sets-zones.svg)

---

# Connecting without painting a target

| Approach | Use |
|----------|-----|
| Public IP + open RDP/SSH | Labs only, lock the NSG to *your* IP |
| **Azure Bastion** | Browser admin access; no public IP on VM |
| VPN / private network | Corporate standard |
| Microsoft Entra login for VMs | Sign in with Entra ID + RBAC (VM Administrator / User Login) |

Default mindset: **don’t expose management ports to the whole internet**.

---

# Virtual Machine Scale Sets

![center w:1100 Scale set behind a load balancer with an autoscale profile](../images/04-compute/vm-scale-set.svg)

---

# Scale set settings you'll configure

- **Orchestration:** Flexible (recommended) vs Uniform — can't change later
- **Instance count + autoscale:** min / max / default; metric rules or schedules
- **Upgrade policy:** Manual · Automatic · Rolling (apply model changes to instances)
- **Zones** 1-2-3 and **fault domain** spreading
- **Health:** application health extension or LB probe → **automatic repairs**

```bash
az vmss create -g rg-lab -n vmss-web --image Ubuntu2404 --orchestration-mode Flexible \
  --instance-count 2 --zones 1 2 3 --admin-username azureuser --generate-ssh-keys
```

---

# App Service — plans and scaling

![center w:1100 App Service plan hosting apps; scale up vs scale out; tiers](../images/04-compute/app-service-plan.svg)

---

# App Service — slots, domains, TLS, networking

![center w:1100 Deployment slot swap and domain, TLS, inbound, outbound and backup settings](../images/04-compute/app-service-slots-networking.svg)

---

# App Service daily tasks

- Create Web App + runtime (.NET, Node, Java, Python…) on a plan
- Deploy from zip / GitHub Actions / Azure Pipelines (**Deployment Center**)
- **Scale up** (bigger tier) or **out** (more instances, autoscale rules)
- **Slots:** deploy to staging → swap; mark connection strings as *slot settings*
- **Custom domain:** CNAME (or A + TXT) → add in *Custom domains* → bind a certificate
- **TLS:** free App Service managed certificate or import from Key Vault; *HTTPS Only* on; min TLS 1.2
- **Backup:** automatic hourly backups on Basic+; custom backups to a storage account

---

# Containers — lightweight packaging

![center w:1100 Build, push to ACR, run on ACI or Container Apps](../images/04-compute/containers-acr-aci-aca.svg)

---

# Containers: sizing and scaling

| | Azure Container Instances | Azure Container Apps |
|-|---------------------------|----------------------|
| Sizing | CPU + memory per container group | CPU + memory per replica (from workload profile) |
| Scaling | None built in — run more groups | **Min / max replicas** + scale rules (HTTP, CPU, memory, queue) |
| Scale to zero | n/a (you stop it) | Yes (min replicas = 0) |
| Updates | Redeploy | **Revisions** with traffic splitting |

```bash
az acr build -r crlabalex -t web:v1 .
az containerapp up -n app-web -g rg-lab --image crlabalex.azurecr.io/web:v1 --ingress external --target-port 80
```

---

# Templates — stop clicking twice

![center w:1100 Bicep compiles to ARM JSON which Azure Resource Manager deploys](../images/04-compute/arm-bicep-flow.svg)

---

# Reading a template (exam skill)

| Section | Meaning |
|---------|---------|
| `parameters` / `param` | Values you pass at deploy time |
| `variables` / `var` | Values computed inside the template |
| `resources` / `resource` | What to create: `type@apiVersion`, name, location, properties |
| `dependsOn` | Order (Bicep infers most of it from references) |
| `outputs` / `output` | Values returned after deploy (e.g. an endpoint URL) |

Typical exam edits: change a SKU, add a parameter, add a tag, fix a dependency.
Use `what-if` before deploying to Prod.

---

# Demo (25 min)

1. Create a small Linux VM in a zone — show disks / NIC / NSG; add a data disk
2. Restrict SSH; connect with Bastion
3. Create **App Service** (B1) → browse default page → add a staging slot (needs S1: scale up first)
4. Swap slots; show Deployment Center
5. `az acr build` → run the image on Container Apps
6. Portal: export the RG as a template → `az bicep decompile`

---

# Scenarios

1. Internal line-of-business web API, team knows .NET, no desire to patch Windows
2. Vendor appliance that “must be a VM” — and must survive a datacenter outage
3. Nightly batch that runs 20 minutes in a container
4. Website traffic triples every Monday 9–11 am
5. New release must go live with zero downtime and an instant rollback

---

# Exam focus (AZ-104)

**ARM templates / Bicep**
- ☐ Interpret, modify, deploy; export a deployment; convert ARM JSON → Bicep

**Virtual machines**
- ☐ Create · encryption at host · move (RG / sub / region) · sizes · disks · zones & availability sets · scale sets

**Containers**
- ☐ ACR · ACI · Container Apps · sizing and scaling

**App Service**
- ☐ Plans & scaling · create app · TLS & certificates · custom DNS · backup · networking · deployment slots

---

# Summary

- Match **control vs convenience** (VM vs App Service vs containers)
- Zones / availability sets / scale sets for resilience; protect admin access with Bastion
- App Service: plan = cost + scale; slots = safe releases
- Automate repeats with Bicep / ARM; turn machines off; clean disks

---

# Next

➡️ **Module 05 — Networking** · lab: **[Lab 04](../Labs/04-Compute-VM-and-App-Service.md)** · AZ-104 deep dive: [10](../Labs/10-Infrastructure-as-Code-Bicep.md) · [11](../Labs/11-Compute-Scale-Sets-and-App-Service-Slots.md) · [12](../Labs/12-Containers-ACR-ACI-Container-Apps.md)

How resources talk — and how you stop the wrong traffic
