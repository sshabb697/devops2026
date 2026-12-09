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
footer: Azure Administrator (AZ-104) | 07 Daily Playbook
---

# Module 07
## Daily Playbook

Habits and a simple order of operations for real Azure work

---

# Your job in one sentence

**Keep workloads running, secure, recoverable, and cost-aware** — using the portal, CLI, and automation.

Everything in this course supports that sentence.

---

# Monday checklist (lightweight)

- ☐ Any **budget / cost** anomalies since last week?
- ☐ Critical **alerts** firing or silenced wrongly?
- ☐ Unused lab / old RGs to delete?
- ☐ Access requests pending (joiners/leavers)?
- ☐ Backup jobs healthy for Prod?
- ☐ Azure Advisor: new high-impact recommendations?

10 minutes prevents many Friday fires.

---

# When someone asks “create X”

1. **Which subscription / RG / Env?** (Dev ≠ Prod)
2. **Who needs access?** (group + least privilege)
3. **Network?** (VNet/subnet/NSG / public or private)
4. **Data?** (storage redundancy, backup)
5. **How will we know it’s healthy?** (metrics + alert)
6. **Tags + naming** before you click Create

Skipping 1–2 causes half of cleanup tickets later.

---

# Troubleshooting order (save this)

![center w:1100 Six-step troubleshooting ladder with the Azure tool for each step](../images/07-playbook/troubleshooting-ladder.svg)

---

# Decision cheatsheet

| Situation | Prefer |
|-----------|--------|
| Web/API, little OS need | App Service |
| Custom OS / agent | VM (in a zone) |
| Temporary file share with partner | SAS (short expiry, stored access policy) |
| Prod data off internet | Private endpoint + private DNS |
| New teammate access | Group + RG-scoped role |
| Stop accidental delete | Resource lock on Prod |
| Block bad configurations | Azure Policy (Deny) |
| Notify on outage | Metric alert + action group |
| Recover from a region outage | Azure Site Recovery |

---

# Cost hygiene (non-negotiable)

- Delete lab RGs when done
- Hunt orphaned **disks, NICs, public IPs**
- Right-size or deallocate idle VMs
- Watch egress and GRS where LRS would do for Dev
- Tag for Cost Analysis; set **budgets** with alerts

Cloud waste is usually **forgotten resources**, not fancy SKUs.

---

# Security hygiene

- No Owner on subscription “for convenience”
- No secrets in Git or screenshots
- Rotate keys if they were shared
- Prefer **managed identity** over embedding secrets
- Review guest users quarterly
- No management ports open to the internet — Bastion instead

---

# Capstone — build a personal lab stack

![center w:1100 Capstone architecture in one resource group](../images/07-playbook/capstone-architecture.svg)

---

# How this ties to DevOps

| Azure skill | Used when you… |
|-------------|----------------|
| RG + App Service | Deploy from pipeline |
| RBAC / service connection | Let pipeline deploy safely |
| VNet / NSG | Secure app environments |
| Monitor / alerts | Know deploys broke Prod |
| Storage | Artifacts, static files, logs |
| Bicep | Same environment every time |

Next step: [Azure DevOps course](../../Azure-DevOps-6-Day-Course/) / [.NET workshop](../../Azure-DevOps-6-Day-Course/DotNet-Deployment-Workshop/).

---

# Preparing for the AZ-104 exam

1. Finish every lab **without** the instructions open, then delete the RG
2. Re-read each module's **Exam focus** slide; tick what you can do from memory
3. Take the free **Practice Assessment** on Microsoft Learn ([aka.ms/AZ104-LearnPA](https://aka.ms/AZ104-LearnPA))
4. Try the **exam sandbox** ([aka.ms/examdemo](https://aka.ms/examdemo)) to learn the question formats
5. Learn in the portal **and** CLI — questions show both, plus ARM/Bicep snippets

Passing score: **700**. You may use Microsoft Learn during the exam (open book, but the clock is tight).

---

# Closing

You don’t need to know every Azure service.

You need to:

1. Organize cleanly
2. Grant least privilege
3. Choose the right place to run apps
4. Connect and lock down networks
5. Watch, alert, and back up

That’s day-to-day Azure.

---

# You’re ready to practice

Open the portal → create `rg-lab-<you>` → build something small → **delete it**.

Capstone: **[Lab 07](../Labs/07-Capstone-Mini-Stack.md)**

Questions welcome — bring real scenarios from your workplace.
