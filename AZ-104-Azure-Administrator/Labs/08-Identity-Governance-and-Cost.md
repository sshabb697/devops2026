# Lab 08 — Identity, Governance & Cost (AZ-104)

**Time:** 60–75 minutes  
**Goal:** Manage users and guests, configure self-service password reset (SSPR), use management groups, auto-remediate tags with Azure Policy, and control spend with a budget and Advisor.

**Exam domain:** Manage Azure identities and governance (20–25%)

## Prerequisites

- Lab 02 done (you know groups, RBAC and Policy basics)
- Resource group `rg-lab-<yourname>` exists
- **Entra role:** User Administrator (or Global Administrator) in a *training* tenant  
  > ⚠️ Do **not** do Parts A–B in your company's production tenant. Ask the instructor for a lab tenant.
- **Licensing:** SSPR for cloud users needs **Microsoft Entra ID P1/P2** (a free P1/P2 trial is fine). Without it, read through Part B.

---

## Part A — Users, guests & group membership (15 min)

1. Portal → **Microsoft Entra ID → Users → + New user → Create new user**:
   - UPN: `lab-<yourname>-user1@<tenant>.onmicrosoft.com`
   - Display name: `Lab User 1`
   - Auto-generate password → **copy it**
   - **Properties → Usage location:** your country (required later for licences)
2. **+ New user → Invite external user**:
   - Email: a personal address you own (or a classmate's)
   - Note **User type = Guest** in the user list
3. Create a group: **Groups → New group**
   - Type **Security**, name `grp-lab-<yourname>-sspr`, membership **Assigned**
   - Add `Lab User 1` as a member
4. *(P1 only, optional)* Create a **Dynamic user** group with rule  
   `(user.department -eq "Finance")` → set Lab User 1's **Department** to `Finance` → wait a few minutes and the user appears.

CLI equivalent (Cloud Shell):

```bash
DOMAIN=$(az rest --method get --url https://graph.microsoft.com/v1.0/domains \
  --query "value[?isDefault].id" -o tsv)
az ad user create --display-name "Lab User 2" \
  --user-principal-name lab-<yourname>-user2@$DOMAIN \
  --password 'Ch@ngeMe-12345!' --force-change-password-next-sign-in true
az ad group member add --group grp-lab-<yourname>-sspr \
  --member-id $(az ad user show --id lab-<yourname>-user2@$DOMAIN --query id -o tsv)
```

✅ **Checkpoint:** One member user, one guest user, and one security group with members.

---

## Part B — Self-service password reset (15 min)

1. **Entra ID → Protection → Password reset → Properties**
   - SSPR enabled: **Selected** → choose `grp-lab-<yourname>-sspr` → Save
2. **Authentication methods:** methods required = **1**; tick **Email** (and **Mobile phone** if you like) → Save
3. **Registration:** "Require users to register when signing in" = **Yes**
4. Open a **private browser window** → sign in as Lab User 1 → change the temporary password → register an email address.
5. Sign out → go to `https://aka.ms/sspr` → reset the password using the email code.

> 💡 Exam points: SSPR is scoped to **None / Selected (one group) / All**; administrators always have SSPR with a **2-method** policy; writing back to on-premises AD needs **password writeback** (Entra Connect / Cloud Sync).

✅ **Checkpoint:** Lab User 1 reset their own password without help from an admin.

---

## Part C — Management groups (10 min, instructor may demo)

1. Portal → **Management groups** → **+ Create**
   - ID: `mg-lab-<yourname>` · display name `Lab <yourname>`
2. Open the new MG → look at the **hierarchy**: Tenant Root Group → your MG.
3. *(Only if you own a spare subscription)* **+ Add subscription** → move it under your MG.
4. Open **Access control (IAM)** on the MG → note that a role assigned here **inherits** down to every subscription, RG and resource below it.

```bash
az account management-group create --name mg-lab-<yourname> --display-name "Lab <yourname>"
az account management-group show --name mg-lab-<yourname> --expand -o jsonc
```

> 💡 Exam points: up to **6 levels** below the root; one parent per MG/subscription; Policy and RBAC assigned to an MG flow down.

✅ **Checkpoint:** Your management group appears under the Tenant Root Group.

---

## Part D — Policy with remediation: inherit a tag (15 min)

Lab 02 *denied* resources without a tag. This time Azure Policy will **fix** the tag for you (the `Modify` effect).

1. Tag the RG: `rg-lab-<yourname>` → **Tags** → `CostCenter = 1234`.
2. Create a resource **without** tags (cheap):
   ```bash
   az network public-ip create -g rg-lab-<yourname> -n pip-before-policy --sku Standard
   ```
3. **Policy → Definitions** → search **"Inherit a tag from the resource group if missing"** → **Assign**:
   - Scope: `rg-lab-<yourname>`
   - Parameter **Tag Name**: `CostCenter`
   - **Remediation:** tick **Create a remediation task** → system-assigned managed identity (the portal grants it **Contributor**)
4. Create a new untagged resource:
   ```bash
   az network public-ip create -g rg-lab-<yourname> -n pip-after-policy --sku Standard
   az network public-ip show -g rg-lab-<yourname> -n pip-after-policy --query tags
   ```
   → tag `CostCenter: 1234` was **added on create** (allow 5–15 min after assigning before you test).
5. For the *existing* `pip-before-policy`: **Policy → Remediation** → check that the task ran (or create one) → then confirm the tag is there.

✅ **Checkpoint:** Both public IPs carry `CostCenter = 1234`, but only one of them needed a remediation task.

---

## Part E — Budget, cost analysis & Advisor (15 min)

1. Open `rg-lab-<yourname>` → **Cost Management → Budgets → + Add**
   - Name `budget-lab-<yourname>` · reset **Monthly** · amount e.g. **10** (your currency)
   - Alert conditions:
     - **Actual** at **80 %**
     - **Forecasted** at **100 %**
   - Alert recipients: your email (or the action group `ag-lab-<yourname>` from Lab 06)
2. **Cost analysis** → group by **Resource** and by **Tag: CostCenter**.
3. Portal → **Advisor** → **Cost / Security / Reliability** tabs → open one recommendation and read the "why".
   ```bash
   az advisor recommendation list --category Cost -o table
   ```

> 💡 Exam points: budgets **alert**, they do **not stop** resources. Use **action groups** to automate a response. Cost data can be up to 24 h behind.

✅ **Checkpoint:** A budget with actual and forecast thresholds exists for your RG.

---

## Deliverables

- [ ] Member user + guest user + security group
- [ ] SSPR enabled for a selected group and tested (or walked through)
- [ ] Management group created (screenshot of hierarchy)
- [ ] `Modify` policy auto-tags new resources; remediation fixed an old one
- [ ] RG budget with 80 % actual / 100 % forecast alerts
- [ ] One Advisor recommendation explained in your own words

## Cleanup

```bash
az network public-ip delete -g rg-lab-<yourname> -n pip-before-policy
az network public-ip delete -g rg-lab-<yourname> -n pip-after-policy
az account management-group delete --name mg-lab-<yourname>
az ad user delete --id lab-<yourname>-user2@<tenant>.onmicrosoft.com
```

- Policy → Assignments → delete the inherit-tag assignment (and its managed identity role assignment).
- Entra → delete Lab User 1, the guest and `grp-lab-<yourname>-sspr`; set SSPR back to **None** if this is a shared tenant.

## Reflection

1. Why is `Modify` + remediation friendlier than `Deny` for tags?
2. Who in your organisation should receive budget alerts — and what would they do?
3. Where would you put a "Reader for auditors" assignment so it covers every subscription?

➡️ Next: [Lab 09 — Storage data protection](./09-Storage-Data-Protection-and-Lifecycle.md)
