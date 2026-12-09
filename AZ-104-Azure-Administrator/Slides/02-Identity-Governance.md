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
footer: Azure Administrator (AZ-104) | 02 Identity & Governance
---

# Module 02
## Identity & Access

Give people (and apps) the access they need — and nothing more

---

# Why this matters every week

Common tickets:

- “Add the new developer to the Dev project”
- “Vendor needs temporary read access”
- “Who deleted that resource?”
- “Please don’t give everyone Owner on the subscription”

Access design is **security + speed**. Bad access slows teams *and* causes incidents.

---

# Microsoft Entra ID — what lives in the tenant

![center w:1100 Entra ID users, groups, guests and workload identities reaching Azure through RBAC](../images/02-identity/entra-objects.svg)

---

# Users and groups in practice

| Task | Where / how |
|------|-------------|
| Create a user | Entra admin center → Users → New user (or `az ad user create`) |
| Bulk create | Users → **Bulk operations** → CSV upload |
| Edit properties | Job title, department, **usage location** (needed before licensing) |
| Group types | **Security** (access) vs **Microsoft 365** (mailbox, Teams) |
| Membership | **Assigned** (manual) or **Dynamic** rules, e.g. `user.department -eq "Sales"` (P1) |

Deleted users stay **soft-deleted for 30 days** → restore from *Deleted users*.

---

# Licenses, guests and SSPR

**Licenses**
- Assign to a **group** (group-based licensing) → joiners get them automatically
- User needs a **usage location** first

**External users (B2B guests)**
- Invite by email → `UserType = Guest`; control who can invite in *External collaboration settings*
- Time-box access; review and remove guests when the project ends

**Self-service password reset (SSPR)**
- Scope: **None / Selected group / All**; choose methods and how many are required
- Reset needs Entra ID **P1/P2** (or Microsoft 365 Business Standard+); writeback to on-prem AD needs P1/P2 or M365 Business Premium

---

# Groups first (habit)

| Do this | Avoid this |
|---------|------------|
| Create group `grp-app-dev` | Assigning roles to 20 individuals |
| Put users in the group | Forgetting to remove leavers |
| Assign RBAC to the group | Mystery direct assignments |

When someone joins/leaves → change **group membership**, not 15 role assignments.

---

# Azure RBAC = who + what + where

![center w:1080 Role assignment equals security principal plus role definition plus scope](../images/02-identity/rbac-assignment.svg)

---

# Roles you’ll use constantly

| Role | Daily meaning |
|------|----------------|
| **Reader** | Look, don’t touch |
| **Contributor** | Create/change resources; **cannot** grant access |
| **Owner** | Everything + can grant access — use sparingly |
| **User Access Administrator** | Manage access only |
| **Role Based Access Control Administrator** | Manage assignments, can be limited by conditions |
| Job roles (VM Contributor, Storage Blob Data Reader…) | Narrower than Contributor |

**Golden rule:** prefer Contributor on **one RG**, not Owner on the whole subscription.

---

# Scope and inheritance

![center w:1100 Assignments flow down the hierarchy and add up](../images/02-identity/rbac-scope-inheritance.svg)

---

# Interpreting access (exam favorite)

- Portal → resource → **Access control (IAM)** → **Check access** → pick a user → see effective roles
- **Role assignments** tab shows *where* each assignment comes from (“This resource” vs “Inherited”)
- Effective access = **union** of all role assignments at this scope and above
- Control plane (`Actions`) ≠ data plane (`DataActions`): Owner of a storage account can’t read blobs with Entra auth unless they also have a **Storage Blob Data** role

```bash
az role assignment list --assignee alex@contoso.com --all -o table
```

---

# Scope examples (real life)

| Request | Sensible assignment |
|---------|---------------------|
| Dev team builds Contoso Web (Dev) | Contributor on `rg-contoso-web-dev` |
| Auditor needs visibility | Reader on subscription or management group |
| Pipeline deploys to App Service | Service principal / managed identity + Website Contributor on that RG |
| App reads blobs | Managed identity + Storage Blob Data Reader on the container |
| Help desk resets passwords only | Entra role (Helpdesk / Password Administrator) — **no** Azure role |

---

# Every request passes the same gates

![center w:1100 Entra ID, RBAC, Azure Policy and resource lock checks with their error codes](../images/02-identity/governance-gates.svg)

---

# Azure Policy — guardrails, not people

| RBAC | Policy |
|------|--------|
| *Who* is allowed to act | *What* configuration is allowed |
| “Alex can create resources here” | “Everything must have tag Env” |
| | “No public storage accounts in Prod” |

Use Policy so mistakes are blocked **even for Owners and Contributors**.

---

# How Azure Policy works

![center w:1100 Policy definition, initiative, assignment, evaluation, compliance and effects](../images/02-identity/azure-policy-flow.svg)

---

# Policy you will actually assign

| Built-in definition | Effect | Why |
|---------------------|--------|-----|
| Allowed locations | Deny | Data residency |
| Allowed virtual machine size SKUs | Deny | Stop expensive VMs in labs |
| Require a tag on resource groups | Deny | Ownership + cost |
| Inherit a tag from the resource group if missing | Modify | Auto-fix tags |
| Storage accounts should disable public network access | Audit / Deny | Security baseline |

```bash
az policy assignment create --name require-env \
  --policy "<definition-id>" --scope /subscriptions/<sub>/resourceGroups/rg-lab-alex \
  --params '{"tagName":{"value":"Env"}}'
```

---

# Locks + Policy + RBAC + tags together

| Control | Answers |
|---------|---------|
| RBAC | Right **people** |
| Policy | Right **configurations** |
| Locks | Hard stop on **delete / change** for critical resources |
| Tags | **Find** & cost-allocate |

That’s everyday governance — not bureaucracy for its own sake.

---

# Demo (15 min)

1. Create a user and a guest; set usage location; add both to `grp-lab-contributors`
2. Assign **Reader** on `rg-lab-demo` → show they cannot create
3. Switch to **Contributor** → create a cheap resource
4. **Check access** on the RG → read the effective roles
5. Assign Policy: require tag `Env` → create without the tag → see `RequestDisallowedByPolicy`
6. Show the compliance view after evaluation

---

# Scenarios — what would you do?

1. Intern needs to *see* Prod metrics but not change anything
2. Vendor uploads files to one storage account for 3 days
3. Someone asks for Owner “because Contributor couldn’t assign access to a teammate”
4. A Contributor deleted a Prod VNet — what two controls would have stopped it?

---

# Exam focus (AZ-104)

**Manage Microsoft Entra users and groups**
- ☐ Create users and groups; manage properties
- ☐ Manage licenses; manage external users; configure SSPR

**Manage access to Azure resources**
- ☐ Manage built-in roles; assign roles at different scopes; interpret access assignments

**Manage Azure subscriptions and governance**
- ☐ Implement and manage **Azure Policy**

---

# Summary

- Use **groups** + **least privilege** + **smallest scope**
- Contributor ≠ can manage access; Entra roles ≠ Azure roles
- Policy catches bad configurations; RBAC manages people; locks stop deletes
- Review access when people join, leave, or change projects

---

# Next

➡️ **Module 03 — Storage** · lab: **[Lab 02](../Labs/02-Identity-RBAC-and-Policy.md)** · AZ-104 deep dive: [Lab 08](../Labs/08-Identity-Governance-and-Cost.md)

Where files live, how to share them safely, how to not leak keys
