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
footer: Azure Administrator (AZ-104) | Intro
---

# Azure Administrator (AZ-104)
## Skills for day-to-day Azure work

Create, secure, run, connect, and keep cloud resources healthy

---

# Who this is for

People who will **use Azure at work**:

- Developers deploying apps
- Admins / support engineers
- DevOps / platform beginners
- Anyone who opens the Azure portal and thinks “where do I start?”

**Goal:** confidence for Monday morning tasks, plus a solid base if you sit the **AZ-104** exam.

---

# What “day-to-day Azure” looks like

Typical requests you will get:

- “Create a place for this app to run”
- “Give the new joiner access — but only to Dev”
- “Upload these files / share them safely”
- “Why can’t the server reach the database?”
- “We got a bill spike — what happened?”
- “Something is down — how do we know next time?”

This course answers those with **concepts + diagrams + demos + labs**.

---

# Course map

![center w:1100 Course map: seven modules mapped to AZ-104 exam domains](../images/00-intro/course-map.svg)

---

# What each module teaches

| # | Module | You will learn to… |
|---|--------|--------------------|
| 01 | Fundamentals | Organize management groups, subscriptions, RGs, tags, cost |
| 02 | Identity & access | Users, groups, guests, RBAC, Policy, locks |
| 03 | Storage | Accounts, redundancy, tiers, SAS, Files, data protection |
| 04 | Compute | VMs, availability, scale sets, App Service, containers, Bicep |
| 05 | Networking | VNets, NSGs, peering, private endpoints, DNS, load balancing |
| 06 | Monitor & protect | Metrics, logs (KQL), alerts, Network Watcher, backup, ASR |
| 07 | Daily playbook | Habits, troubleshooting order, capstone |

---

# AZ-104 exam at a glance

| Domain (skills measured as of April 17, 2026) | Weight | Module |
|-----------------------------------------------|--------|--------|
| Manage Azure identities and governance | 20–25% | 01, 02 |
| Implement and manage storage | 15–20% | 03 |
| Deploy and manage Azure compute resources | 20–25% | 04 |
| Implement and manage virtual networking | 15–20% | 05 |
| Monitor and maintain Azure resources | 10–15% | 06 |

- Passing score: **700** (scale 1–1000)
- Certification renews **yearly** with a free online assessment on Microsoft Learn
- Official study guide: [aka.ms/AZ104-StudyGuide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/az-104)

---

# How we will learn

1. **Why it matters** — real workplace story
2. **How it works** — one clear diagram
3. **Demo** — Azure portal / CLI
4. **Lab** — you build it
5. **Scenario** — “what would you do if…?”

Each module ends with an **Exam focus** slide listing the matching AZ-104 skills.

> Prefer understanding **choices** over memorizing every product name.

---

# Azure vs Azure DevOps

| Azure (this course) | Azure DevOps |
|---------------------|--------------|
| Cloud platform — where apps and data live | Tools — Git, Pipelines, Boards |
| VMs, VNets, Storage, App Service | Build, test, deploy automation |
| “Create and run infrastructure” | “Automate delivery” |

You usually need **both**: host on Azure, ship with DevOps pipelines.

---

# Student setup

- ☐ Microsoft account + Azure subscription ([free account](https://azure.microsoft.com/free/))
- ☐ [portal.azure.com](https://portal.azure.com)
- ☐ Optional: Azure CLI, Bicep CLI, VS Code
- ☐ A second screen helps for labs

---

# Lab ground rules (save money & chaos)

- One RG per person: `rg-lab-<yourname>`
- Always tag: `Owner`, `Env=Lab`
- Prefer cheap SKUs (Free / B1 / Burstable)
- **Delete** the RG when the lab is done
- Never put real production secrets in lab accounts

---

# What success looks like

By the end you can:

1. Create a clean resource group and explain what belongs in it
2. Give a teammate access without over-permissioning
3. Store files and share them with a time-limited link
4. Deploy a simple web app (App Service or VM)
5. Draw a basic VNet + NSG for that app
6. Set an alert, take a backup, and know where to look when something fails

---

# Labs

Each module has a matching hands-on lab under `Labs/`:

Portal & tags → RBAC → Storage → VM/App Service → VNet → Alerts → **Capstone**

Extra practice: **Day 1 infrastructure challenges** (VNet, VM, ARM, peering, load balancer…)

---

# Next

➡️ **Module 01 — Azure Fundamentals** · then **[Lab 01](../Labs/01-Portal-Resource-Groups-and-Tags.md)**

How Azure is organized · Portal & CLI · Cost awareness
