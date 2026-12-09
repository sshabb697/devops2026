# Lab 15 — Backup Restore & Site Recovery (AZ-104)

**Time:** 60–90 minutes (Site Recovery replication runs in the background)  
**Goal:** Restore real data from Azure Backup (an Azure Files share and a VM), protect blobs with a Backup vault, monitor everything in one place, and run a Site Recovery **test failover** to another region.

**Exam domain:** Monitor and maintain Azure resources (10–15%). "Implement backup and recovery"

## Prerequisites

- Lab 06 done: Recovery Services vault `rsv-lab-<yourname>`
- An Azure Files share (Lab 03) and a small VM (Lab 04/13). Create them again if you deleted them.
- Know your region's **paired / target region** for Part D

---

## Part A — Azure Files: back up and restore a file (15 min)

1. Vault → **+ Backup** → workload **Azure** → **Azure FileShare** → select storage account + share → policy **Daily** → **Enable backup**.
2. Put a file `important.txt` in the share (Portal → share → **Upload**).
3. **Backup items → Azure Storage (Azure Files) → your share → Backup now** (retain 7 days). Wait for the job to finish (**Backup jobs**, ~2–5 min).
4. Delete `important.txt` from the share.
5. Back up item → **File recovery** → **Original location** → browse the recovery point → select `important.txt` → **Restore** (conflict: *Overwrite*).

> 💡 Azure Files backup is **snapshot-based**: the recovery points live as **share snapshots** in the storage account. You can also see them under share → **Snapshots**.

✅ **Checkpoint:** `important.txt` is back in the share.

---

## Part B — VM: on-demand backup & restore options (20 min)

1. Make sure the VM is protected (Lab 06 Part E or: VM → **Backup** → vault + **DefaultPolicy** → Enable).
2. VM → **Backup → Backup now**. The first backup takes **20–60 min**, so continue with Part C and come back.
3. When a recovery point exists, VM → **Backup → Restore VM**. Open each option, but **don't submit**:

| Option | Use when |
| ------ | -------- |
| **Create new** VM | Test a restore side by side; original untouched |
| **Restore disks** | Customise the VM (size, network) or rebuild with a template |
| **Replace existing** | Roll the VM's disks back in place (original disks kept as a safety copy) |
| **Cross Region Restore** | Primary region down. Needs a **GRS vault with CRR enabled** |

4. **File Recovery** (VM → Backup → **File Recovery**): pick a recovery point → **Download script** → mount the recovery volume to copy single files without restoring the whole VM.

✅ **Checkpoint:** At least one VM recovery point exists, and you can explain when to use each restore option.

---

## Part C — Backup vault for blobs + Business Continuity Center (15 min)

Blob, managed disk and PostgreSQL backups use the newer **Backup vault**, not the Recovery Services vault.

1. **Create a resource → Backup vault** → `bv-lab-<yourname>` → redundancy **LRS**.
2. Business Continuity Center (or Backup center) → **+ Configure protection** → datasource **Azure Blobs (Azure Storage)** → vault `bv-lab-<yourname>`.
3. Create a policy with **Operational** backup (e.g. retention 7 days) → select a storage account.
   - The vault's **managed identity** needs **Storage Account Backup Contributor** on the account. Use **Assign missing roles** in the wizard.
4. Open **Business Continuity Center → Protectable resources / Protected items / Jobs**. One pane covers both vault types.

> 💡 Exam points:
>
> | Recovery Services vault | Backup vault |
> | ----------------------- | ------------ |
> | VMs, SQL/SAP in VM, Azure Files, MARS agent, **Site Recovery** | Blobs, managed disks, PostgreSQL, AKS |
>
> - Both kinds of vault support **soft delete** (14 days by default) and **immutability**.
> - Vault redundancy (LRS/GRS) can be changed only **before** the first item is protected.

✅ **Checkpoint:** Storage account blobs show as a protected item in the Backup vault.

---

## Part D — Site Recovery test failover (25 min active + replication wait)

> ⚠️ ASR replicates the VM to another region (billed disks + per-instance licence). Instructors may demo this once for the class.

1. VM → **Disaster recovery** →
   - Target region: e.g. the paired region
   - Accept the defaults (target RG `…-asr`, target VNet, cache storage) → **Review + Start replication**
2. Wait until **Replication health = Healthy** and status **Protected** (initial sync often takes **30–60 min**). Meanwhile:
   - Vault in the **target region** (created automatically) → **Replicated items** → open your VM → see **RPO** and recovery points.
3. **Test failover:** replicated item → **Test failover**
   - Recovery point: **Latest processed**
   - Azure virtual network: pick an **isolated** test VNet (never your production VNet)
4. Check that a VM named `…-test` appears in the target region and boots (Bastion or boot diagnostics).
5. **Cleanup test failover** → add a note → tick "Testing is complete" → the test VM is deleted.

> 💡 Exam points:
> - **Test failover** causes no downtime and doesn't affect replication; always use an isolated network.
> - **Failover** is the real thing, followed by **Commit** and then **Re-protect** to replicate back.
> - **Recovery plans** group VMs and order their failover.

✅ **Checkpoint:** You completed a test failover and its cleanup; replication is still Healthy.

---

## Deliverables

- [ ] Deleted Azure Files file restored from backup
- [ ] VM recovery point + restore options table explained
- [ ] Backup vault protecting blobs (operational backup)
- [ ] ASR replication + test failover + cleanup (or instructor demo notes)

## Cleanup

1. ASR: replicated item → **Disable replication**, then delete the `…-asr` resource group(s) in the target region.
2. Backup items: **Stop backup → Delete backup data**. Soft delete keeps the data for **14 days**. For lab vaults you can turn soft delete off *before* deleting so the vault can be removed straight away. Never do this in production.
3. Delete `bv-lab-<yourname>` after removing its backup instances.
4. Then delete the vaults, or the whole lab RG:
   ```bash
   az group delete -n rg-lab-<yourname> --yes --no-wait
   ```

## Reflection

1. Backup vs Site Recovery: which one answers "ransomware encrypted our files" and which one answers "the region is down"?
2. What is your target **RPO** and **RTO** for a customer-facing app, and which feature meets each?
3. How would you prove to an auditor that restores actually work?

➡️ Next: back to the [Capstone (Lab 07)](./07-Capstone-Mini-Stack.md) and add backup + monitoring to it, or start exam revision with the "Exam focus" slides in each module.
