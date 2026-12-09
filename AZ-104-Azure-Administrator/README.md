# Azure Administrator (AZ-104) — Teaching Pack

Practical slides, **diagrams, and labs** for day-to-day Azure cloud work: create resources, grant access, store data, run apps, network safely, and keep things healthy and cheap.

> Focus is real admin / DevOps tasks, mapped to the **AZ-104 skills measured as of April 17, 2026**. Every module ends with an *Exam focus* slide.

---

## What you will teach

| Module | Everyday skills | Slides | Lab |
| ------ | --------------- | ------ | --- |
| Intro | What Azure is for; Azure vs Azure DevOps | [00](./Slides/00-Course-Intro.md) | — |
| Fundamentals | Management groups, subscriptions, RGs, tags, locks, cost (budgets, Advisor) | [01](./Slides/01-Azure-Fundamentals.md) | [Lab 01](./Labs/01-Portal-Resource-Groups-and-Tags.md) · [Lab 08](./Labs/08-Identity-Governance-and-Cost.md) |
| Identity & access | Users, groups, licenses, guests, SSPR, RBAC, Azure Policy | [02](./Slides/02-Identity-Governance.md) | [Lab 02](./Labs/02-Identity-RBAC-and-Policy.md) · [Lab 08](./Labs/08-Identity-Governance-and-Cost.md) |
| Storage | Redundancy, tiers, lifecycle, SAS & stored access policies, Files identity, data protection | [03](./Slides/03-Storage.md) | [Lab 03](./Labs/03-Storage-Blob-Files-SAS.md) · [Lab 09](./Labs/09-Storage-Data-Protection-and-Lifecycle.md) |
| Compute | VMs, disks, zones/sets, scale sets, App Service, ACR/ACI/Container Apps, ARM/Bicep | [04](./Slides/04-Compute.md) | [Lab 04](./Labs/04-Compute-VM-and-App-Service.md) · [10](./Labs/10-Infrastructure-as-Code-Bicep.md) · [11](./Labs/11-Compute-Scale-Sets-and-App-Service-Slots.md) · [12](./Labs/12-Containers-ACR-ACI-Container-Apps.md) |
| Networking | VNets, public IPs, NSG/ASG, Bastion, peering, UDR, private endpoints, DNS, load balancer | [05](./Slides/05-Networking.md) | [Lab 05](./Labs/05-Networking-VNet-NSG-Peering.md) · [Lab 13](./Labs/13-Networking-Bastion-UDR-Private-Endpoint.md) |
| Monitor & protect | Metrics, logs & KQL, alerts, Network Watcher, Backup vaults, Site Recovery | [06](./Slides/06-Monitor-Backup.md) | [Lab 06](./Labs/06-Monitor-Alerts-and-Backup.md) · [14](./Labs/14-Monitor-Log-Analytics-KQL-Network-Watcher.md) · [15](./Labs/15-Backup-Restore-and-Site-Recovery.md) |
| Daily playbook | Habits & troubleshooting | [07](./Slides/07-Daily-Playbook.md) | [Lab 07 Capstone](./Labs/07-Capstone-Mini-Stack.md) |

Labs 01–07 are the core track; **Labs 08–15** go deeper on the AZ-104 skills measured. Full lab index: [Labs/README.md](./Labs/README.md)

**Day 1 infrastructure challenges** (VNet, VM, Storage, ARM, Peering, Load Balancer, …):  
[Labs/Day1-Infrastructure-Challenges](./Labs/Day1-Infrastructure-Challenges/README.md)

**Diagrams:** 42 SVG diagrams used by the slides live in [images/](./images/README.md) — regenerate or edit them with `python images/tools/build_diagrams.py`.

---

## AZ-104 exam coverage

| Exam domain | Weight | Module |
| ----------- | ------ | ------ |
| Manage Azure identities and governance | 20–25% | 01, 02 |
| Implement and manage storage | 15–20% | 03 |
| Deploy and manage Azure compute resources | 20–25% | 04 |
| Implement and manage virtual networking | 15–20% | 05 |
| Monitor and maintain Azure resources | 10–15% | 06 |

Source: [AZ-104 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/az-104). Re-check it when Microsoft updates the exam.

---

## How to present the slides

Files use **[Marp](https://marp.app/)** markdown.

1. Install **Marp for VS Code** in Cursor/VS Code.
2. Open a file under `Slides/` → **Open Preview**.
3. Export → PDF or PowerPoint.

```bash
# --allow-local-files is required so the diagrams in images/ are embedded
npx @marp-team/marp-cli Slides/01-Azure-Fundamentals.md --allow-local-files -o Slides/01-Azure-Fundamentals.pptx
npx @marp-team/marp-cli Slides/01-Azure-Fundamentals.md --allow-local-files -o Slides/01-Azure-Fundamentals.pdf
```

---

## How to learn

Work through modules in order: **read the slides → complete the matching lab**.

Pairs with the [Azure DevOps 6-Day Course](../Azure-DevOps-6-Day-Course/): **this pack = Azure cloud**; **DevOps course = CI/CD tooling**.

---

## Prerequisites

- Basic networking (IP, DNS, firewalls)
- Comfortable with a browser and a terminal
- An [Azure](https://azure.microsoft.com/free/) subscription for labs

---

## Tips

- Prefer understanding **choices** (e.g. App Service vs VM) over memorizing every SKU.
- Reuse one resource group (`rg-lab-<yourname>`) across labs, then delete it when you finish.
- After Module 07 / Lab 07, continue with the DevOps course or .NET deployment workshop if that is next for your class.
