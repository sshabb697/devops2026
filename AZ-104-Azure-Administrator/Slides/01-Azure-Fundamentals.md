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
footer: Azure Administrator (AZ-104) | 01 Fundamentals
---

# Module 01
## Azure Fundamentals

How the cloud is organized — and how you work in it every day

---

# Why this module matters

Before you create a VM or a website, you need to know:

- Where does the bill go?
- Where should this resource live?
- How do I find it again next week?
- How do I avoid leaving expensive junk running?

**Organization + habits** beat random clicking in the portal.

---

# Cloud in one slide

**On‑prem:** buy servers → wait → own hardware → pay even when idle

**Azure:** request capacity → minutes later → pay for what you use → someone else runs the datacenter

You still own: **architecture, access, data, and cost discipline**.

---

# Who manages what? (shared responsibility)

![center w:1050 Shared responsibility across on-premises, IaaS, PaaS and SaaS](../images/01-fundamentals/shared-responsibility.svg)

---

# IaaS vs PaaS vs SaaS (choose workload style)

| Model | You manage | Good when… | Examples |
|-------|------------|------------|----------|
| **IaaS** | OS + app | Need full control / custom software | Virtual Machines |
| **PaaS** | App + data | Want to ship features, not patch OS | App Service, Azure SQL |
| **SaaS** | Config + data | Use a finished product | Microsoft 365 |

**Daily tip:** Prefer PaaS when you don’t *need* the OS.

---

# Regions, zones and region pairs

![center w:1100 A region with three availability zones replicating to its paired region](../images/01-fundamentals/regions-zones.svg)

---

# Regions & availability (practical)

| Concept | Why you care |
|---------|--------------|
| **Region** | Latency to users; data residency; which services exist |
| **Availability Zone** | Survive one datacenter failure in the region |
| **Paired region** | Geo-redundant storage, Site Recovery, cross-region restore |

Pick region for **users + compliance + cost**, not by habit.

---

# The hierarchy you will live in

![center w:1100 Tenant, management groups, subscriptions, resource groups and resources](../images/01-fundamentals/resource-hierarchy.svg)

---

# Management groups

- Group subscriptions so **policy and RBAC** apply to many subscriptions at once
- Every tenant has one **Tenant Root Group**; you build a tree under it
- Up to **6 levels** of depth below the root (root and subscription levels not counted)
- A subscription has exactly **one** parent management group

```bash
az account management-group create --name mg-workloads
az account management-group subscription add --name mg-workloads --subscription sub-dev
```

**Example:** assign “Allowed locations = EU only” to `mg-workloads` → every subscription below inherits it.

---

# Subscription vs resource group

**Subscription**
- Who pays; quotas and limits apply here
- Company or team boundary; trusts one Entra tenant
- Can be moved between management groups

**Resource group**
- Lifecycle together (deploy / delete as a set)
- Good place for RBAC (“Dev team owns this RG”)
- Has a region (stores metadata) but can hold resources from any region
- Delete RG → deletes everything inside

**Rule of thumb:** one app + one environment → one RG (e.g. `rg-contoso-web-dev`)

---

# Moving resources

- Move resources **between resource groups or subscriptions**: Portal → *Move* (or `az resource move`)
- Source and target RGs are **locked** during the move (no create/delete)
- Resource IDs change → update scripts, alerts, and role assignments that use them
- Not every resource type can move; always run the portal's **validation** first
- Moving to **another region** is a different job → *Azure Resource Mover* or redeploy

---

# Tags — your future self will thank you

| Tag | Example | Why |
|-----|---------|-----|
| Env | Dev / Test / Prod | Separate risk |
| Owner | email or team | Who to call |
| CostCenter | FIN-100 | Chargeback |
| App | ContosoWeb | Find related resources |

- Tags are **not inherited** from the RG by default → use Azure Policy (*Inherit a tag from the resource group*) to enforce
- Up to 50 tag name/value pairs per resource

Without tags, Cost Management becomes guesswork.

---

# Resource locks (production safety)

| Lock | Effect |
|------|--------|
| **CanNotDelete** | Read + modify OK; delete blocked |
| **ReadOnly** | Read only; no changes, no delete |

- Locks apply to **everyone**, even Owners — remove the lock first
- Inherited by every resource below the scope
- ReadOnly can break things (e.g. listing storage keys is a POST) — test first

Stops “I deleted the wrong thing on Friday evening.”

---

# Tools for daily work

| Tool | Use it when… |
|------|----------------|
| **Portal** | Explore, one-off, show someone |
| **Cloud Shell** | Quick CLI / PowerShell in the browser |
| **Azure CLI / PowerShell** | Repeatable tasks, scripts |
| **Bicep / ARM / Terraform** | Same environment every time |

Start with Portal → graduate to scripts for anything you’ll do twice.

---

# CLI you’ll use this week

```bash
az login
az account show
az group create -n rg-lab-alex -l eastus --tags Owner=alex Env=Lab
az group list -o table
az lock create -n no-delete -g rg-lab-alex --lock-type CanNotDelete
az group delete -n rg-lab-alex --yes --no-wait
```

Create → list → lock → delete. That’s 80% of lab hygiene.

---

# Cost management: see, control, optimize

![center w:1100 Cost analysis, budgets with alerts and action groups, Azure Advisor](../images/01-fundamentals/cost-management.svg)

---

# Cost — part of the job

Daily habits:

- Stop / **deallocate** VMs when idle (disks still cost)
- Delete unused public IPs, disks, NICs, load balancers
- Prefer Burstable / Free / Basic for labs
- Set a **budget** with alert thresholds on the subscription
- Review **Cost analysis by tag** weekly; act on **Azure Advisor** cost recommendations

---

# Demo (10–15 min)

1. Portal home → Management groups → Subscriptions → Resource groups
2. Create `rg-lab-demo` + tags
3. Cost Management → Cost analysis grouped by tag → create a **budget** with 80% alert
4. Azure Advisor → Cost tab
5. Cloud Shell → `az group list -o table`
6. Add a **CanNotDelete** lock, try to delete, then remove the lock

---

# Scenario — discuss

> New project “Inventory API” for Dev.
> Where do you create it? What do you name the RG? Which tags?
> Who should be Owner vs Contributor?
> Finance wants an email when Dev spending passes $300 — how?

---

# Exam focus (AZ-104)

**Manage Azure subscriptions and governance**

- ☐ Configure **management groups**
- ☐ Manage **subscriptions** and **resource groups** (incl. moving resources)
- ☐ Apply and manage **tags**
- ☐ Configure **resource locks**
- ☐ Manage costs with **alerts, budgets, and Azure Advisor**

*(Azure Policy is covered in Module 02.)*

---

# Summary

- Organize with **management group → subscription → RG → resources**
- Tag everything; lock production
- Prefer PaaS when possible
- Treat **cost** as a daily ops task: budgets alert, Advisor suggests, you act

---

# Next

➡️ **Module 02 — Identity & Access** · lab: **[Lab 01](../Labs/01-Portal-Resource-Groups-and-Tags.md)** · AZ-104 deep dive: [Lab 08](../Labs/08-Identity-Governance-and-Cost.md) (Parts C, E)

Who can do what — without opening the whole subscription
