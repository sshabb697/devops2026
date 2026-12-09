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
footer: Azure Administrator (AZ-104) | 03 Storage
---

# Module 03
## Storage

Store, upload, share, and protect data without creating a security mess

---

# Daily storage tasks

- App needs a place for uploads / reports / backups
- Team needs a shared drive in the cloud
- Partner needs a **temporary** download link
- Move lots of files quickly (AzCopy)
- Stop someone browsing your blobs from the internet
- “I deleted the wrong file” — can we get it back?

---

# Storage account = starting point

For most work: **Standard general-purpose v2 (StorageV2)**. Premium = SSD for block blobs, file shares or page blobs.

![center w:1000 Storage account with Blob, Files, Queue and Table services and account settings](../images/03-storage/storage-account.svg)

---

# Redundancy — pick for the business, not habit

![center w:1100 LRS, ZRS, GRS and GZRS compared](../images/03-storage/redundancy.svg)

---

# Redundancy cheat sheet

| Need | Pick |
|------|------|
| Cheapest, dev/test, data you can recreate | **LRS** |
| Stay up if one datacenter in the region fails | **ZRS** |
| Survive a regional disaster | **GRS** (or **GZRS** for both) |
| Read from the secondary at any time | **RA-GRS / RA-GZRS** |

You can change redundancy later (some changes need a conversion request; archived blobs must be rehydrated first).

---

# Blob storage (most common for apps)

- **Container** = folder with an access level: *Private* (default), *Blob*, or *Container*
- Anonymous access must also be allowed on the account → keep it **disabled** unless it's a public website
- Blob types: **block** (files), **append** (logs), **page** (VM disks)

Use for: images, documents, logs, static assets, backup dumps.

```bash
az storage container create --account-name stlabalex --name reports --auth-mode login
az storage blob upload --account-name stlabalex -c reports -f ./q1.pdf --auth-mode login
```

---

# Access tiers + lifecycle management

![center w:1100 Hot, cool, cold and archive tiers and a lifecycle rule timeline](../images/03-storage/access-tiers-lifecycle.svg)

---

# Protect against mistakes

![center w:1100 Soft delete, versioning, snapshots and object replication](../images/03-storage/data-protection.svg)

---

# Data protection settings

| Setting | Where | Typical value |
|---------|-------|---------------|
| Blob soft delete | Account → Data protection | 7–30 days |
| Container soft delete | Account → Data protection | 7–30 days |
| Blob versioning | Account → Data protection | On for important data |
| File share soft delete | Account → File shares settings | On, 7+ days |
| Share snapshots | File share → Snapshots | Manual or via Azure Backup |

Soft delete + versioning together = protection from **delete** *and* **overwrite**.

---

# Encryption

- All data is **encrypted at rest** automatically (AES-256) — you can't turn it off
- Keys: **Microsoft-managed** (default) or **customer-managed** in Key Vault (CMK)
- **Infrastructure encryption** = optional second layer (set at account creation)
- **Encryption scopes** = different keys per container / blob
- In transit: require **secure transfer (HTTPS)** and minimum **TLS 1.2**

---

# How to authorize access

![center w:1100 Access options ranked from Entra ID RBAC to account keys, plus the network layer](../images/03-storage/access-methods.svg)

---

# SAS — the practical sharing tool

A SAS is a signed URL that **expires** and has **limited rights** (read / write / list…).

```text
https://stlabalex.blob.core.windows.net/reports/q1.pdf
  ?sp=r&st=2026-12-09T09:00Z&se=2026-12-10T09:00Z&spr=https&sv=…&sr=b&sig=…
   │     │                    │                       │              │
 perms  start               expiry                  HTTPS only     signature
```

Good pattern:

1. Upload to a **private** container
2. Generate SAS: **read-only**, short expiry, HTTPS only (optionally an IP range)
3. Prefer **user delegation SAS**, or a service SAS bound to a **stored access policy** so you can revoke it

---

# Stored access policies and keys

**Stored access policy** (on a container, share, queue or table)
- Holds start / expiry / permissions on the server side
- Service SAS references it by name → **edit or delete the policy = revoke every SAS**
- Max **5** policies per container

**Access keys**
- Two keys (`key1`, `key2`) → rotate one while apps use the other
- Rotating a key **invalidates every SAS signed with it**
- Better: store in **Key Vault**, enable key-expiry reminders, or disable *Allow storage account key access* and use Entra ID

---

# Network access for storage

| Setting | Effect |
|---------|--------|
| Public network access: **Enabled from all networks** | Anyone with valid auth, from anywhere |
| **Enabled from selected VNets and IPs** | Firewall: allow subnets (service endpoint) + IP ranges |
| **Disabled** + private endpoint | Only through a private IP in your VNet |

- Exceptions: allow **trusted Azure services** (Backup, Monitor…)
- IP rules don't affect requests coming from the **same Azure region** as the account → use VNet rules or private endpoints for those

---

# Azure Files (shared folders)

- Feels like a traditional file share (`\\stlabalex.file.core.windows.net\share`)
- SMB (Windows/Linux/macOS) or NFS (Linux, Premium); mount on VMs or laptops
- Good for lift-and-shift, shared config, department files
- **Azure File Sync** caches shares on Windows Servers on-prem

Don’t use Files when the app expects object storage APIs — use **Blob**.

---

# Identity-based access for Azure Files

![center w:1100 Share-level RBAC plus folder and file level Windows ACLs](../images/03-storage/azure-files-identity.svg)

---

# Tools you’ll actually use

| Tool | Job |
|------|-----|
| Portal / **Storage browser** | Upload a few files, create containers |
| **Azure Storage Explorer** | Desktop app: browse, copy, manage SAS & policies |
| **AzCopy** | Bulk copy / sync between local, accounts, and clouds |
| CLI / PowerShell | Scripted setup |

```bash
azcopy login                                  # Entra ID sign-in
azcopy copy "./reports" "https://stlabalex.blob.core.windows.net/reports" --recursive
azcopy sync "./site" "https://stlabalex.blob.core.windows.net/\$web" --delete-destination=true
```

---

# Demo (20 min)

1. Create StorageV2 account (LRS for lab) — walk the tabs: redundancy, networking, data protection
2. Private container → upload a file → try the URL in a private window (fails)
3. Generate a short-lived **read SAS** → works; create a **stored access policy** → revoke
4. Turn on soft delete → delete a blob → **undelete**
5. Add a lifecycle rule: move to Cool after 30 days
6. Create a **file share** and show mount instructions

---

# Scenarios

1. Marketing needs 20 GB of videos for a campaign this week only
2. App stores user uploads; old files rarely read after 90 days
3. Security says “no public storage endpoints in Prod”
4. A SAS link leaked on a forum — what do you do right now?
5. Compliance needs a copy of `invoices` in a second region, but not the whole account

---

# Exam focus (AZ-104)

**Configure access to storage**
- ☐ Storage firewalls & VNets · SAS tokens · stored access policies · access keys · identity-based access for Azure Files

**Configure and manage storage accounts**
- ☐ Create/configure accounts · redundancy · object replication · encryption · Storage Explorer & AzCopy

**Configure Azure Files and Azure Blob Storage**
- ☐ File shares · containers · tiers · blob & container soft delete · Files snapshots & soft delete · lifecycle management · versioning

---

# Summary

- Blob for objects; Files for SMB/NFS shares
- Choose redundancy and tiers for **risk vs cost**; automate tiers with lifecycle rules
- Share with **Entra RBAC or SAS**, not permanent keys; use stored access policies to revoke
- Turn on soft delete + versioning; lock down the network for production data

---

# Next

➡️ **Module 04 — Compute** · lab: **[Lab 03](../Labs/03-Storage-Blob-Files-SAS.md)** · AZ-104 deep dive: [Lab 09](../Labs/09-Storage-Data-Protection-and-Lifecycle.md)

Where should this application run?
