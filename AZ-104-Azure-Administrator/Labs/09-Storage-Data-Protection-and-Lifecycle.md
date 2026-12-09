# Lab 09 — Storage: Data Protection, Lifecycle & Replication (AZ-104)

**Time:** 60–75 minutes  
**Goal:** Turn on soft delete and versioning and recover deleted data, move blobs between tiers with a lifecycle rule, revoke access with a stored access policy, copy with AzCopy, and set up object replication.

**Exam domain:** Implement and manage storage (15–20%)

## Prerequisites

- Lab 03 done (storage account, containers, SAS basics)
- Cloud Shell (Bash). Everything below uses the CLI; the matching Portal blade is named in each part.

Set variables once (each account name must be globally unique, lowercase, 3–24 chars):

```bash
RG=rg-lab-<yourname>
LOC=<region>
SRC=stsrc<yourname>01
DST=stdst<yourname>01

az storage account create -g $RG -n $SRC -l $LOC --sku Standard_LRS --kind StorageV2 \
  --min-tls-version TLS1_2 --allow-blob-public-access false
az storage account create -g $RG -n $DST -l $LOC --sku Standard_LRS --kind StorageV2 \
  --min-tls-version TLS1_2 --allow-blob-public-access false

# lab shortcut: use the account key (production → Entra ID + RBAC)
KEY=$(az storage account keys list -g $RG -n $SRC --query [0].value -o tsv)
az storage container create --account-name $SRC --account-key $KEY -n docs
az storage container create --account-name $SRC --account-key $KEY -n logs
```

---

## Part A — Soft delete & versioning (15 min)

Portal: storage account → **Data management → Data protection**.

1. Enable protection on the source account:
   ```bash
   az storage account blob-service-properties update -g $RG -n $SRC \
     --enable-delete-retention true --delete-retention-days 7 \
     --enable-container-delete-retention true --container-delete-retention-days 7 \
     --enable-versioning true --enable-change-feed true
   ```
2. Upload a file twice to create two versions:
   ```bash
   echo "v1 - original" > report.txt
   az storage blob upload --account-name $SRC --account-key $KEY -c docs -n report.txt -f report.txt
   echo "v2 - someone overwrote me" > report.txt
   az storage blob upload --account-name $SRC --account-key $KEY -c docs -n report.txt -f report.txt --overwrite
   az storage blob list --account-name $SRC --account-key $KEY -c docs --include v \
     --query "[].{name:name, version:versionId, current:isCurrentVersion}" -o table
   ```
3. **Restore the old version.** Portal → container `docs` → `report.txt` → **Versions** → select v1 → **Make current version**.
4. **Delete and undelete.** Delete the blob, then turn on **Show deleted blobs** in the Portal (CLI: `--include d`) and **Undelete**.
5. **Delete a whole container** (`logs`) → container list → **Show deleted containers** → **Undelete**.

> 💡 Exam points:
> - With versioning **on**, deleting a blob just makes the current version a previous version.
> - Blob soft delete covers **1–365 days**.
> - Container soft delete is a separate setting from blob soft delete.
> - Point-in-time restore needs versioning, change feed **and** blob soft delete.

✅ **Checkpoint:** You brought back an overwritten version, a deleted blob and a deleted container.

---

## Part B — Access tiers & lifecycle management (15 min)

Portal: storage account → **Data management → Lifecycle management**.

1. Upload a "log" and change its tier by hand:
   ```bash
   echo "app log line" > app.log
   az storage blob upload --account-name $SRC --account-key $KEY -c logs -n 2026/app.log -f app.log
   az storage blob set-tier --account-name $SRC --account-key $KEY -c logs -n 2026/app.log --tier Cool
   az storage blob show --account-name $SRC --account-key $KEY -c logs -n 2026/app.log \
     --query properties.blobTier
   ```
2. Create a lifecycle rule:
   ```bash
   cat > policy.json <<'EOF'
   {
     "rules": [
       {
         "enabled": true,
         "name": "logs-cool-archive-delete",
         "type": "Lifecycle",
         "definition": {
           "filters": { "blobTypes": [ "blockBlob" ], "prefixMatch": [ "logs/" ] },
           "actions": {
             "baseBlob": {
               "tierToCool":    { "daysAfterModificationGreaterThan": 30 },
               "tierToArchive": { "daysAfterModificationGreaterThan": 90 },
               "delete":        { "daysAfterModificationGreaterThan": 365 }
             },
             "version": { "delete": { "daysAfterCreationGreaterThan": 90 } }
           }
         }
       }
     ]
   }
   EOF
   az storage account management-policy create -g $RG --account-name $SRC --policy @policy.json
   ```
3. Portal → Lifecycle management → open the rule in **Code view** and in **List view**.
4. *(Optional)* Set a test blob to **Archive**, then try to download it. It fails until you **rehydrate** it to Hot/Cool, which takes hours.

> 💡 Exam points:
> - `prefixMatch` starts with the **container name**.
> - Lifecycle rules run about **once a day**.
> - Archive is **offline**; rehydration uses Standard or High priority.
> - Early-deletion fees apply: **Cool** 30 days, **Cold** 90 days, **Archive** 180 days.

✅ **Checkpoint:** A lifecycle policy exists that moves `logs/` blobs to Cool, then Archive, then deletes them.

---

## Part C — Stored access policy (revocable SAS) (10 min)

A normal service SAS can't be revoked without rotating the account key. A SAS tied to a **stored access policy** can be revoked.

```bash
EXP=$(date -u -d "+1 day" '+%Y-%m-%dT%H:%MZ')
az storage container policy create --account-name $SRC --account-key $KEY \
  -c docs -n read-only --permissions rl --expiry $EXP

SAS=$(az storage blob generate-sas --account-name $SRC --account-key $KEY \
  -c docs -n report.txt --policy-name read-only -o tsv)
URL="https://$SRC.blob.core.windows.net/docs/report.txt?$SAS"
curl -s "$URL"            # works

az storage container policy delete --account-name $SRC --account-key $KEY -c docs -n read-only
sleep 30; curl -s "$URL"  # now AuthenticationFailed
```

> 💡 Exam points:
> - A container can have at most **5** stored access policies.
> - Policy changes can take up to **30 seconds** to apply.
> - A **user delegation SAS** (signed with Entra credentials) is the most secure kind.

✅ **Checkpoint:** The same SAS URL works, then stops working after you delete the policy.

---

## Part D — AzCopy & object replication (15 min)

1. **AzCopy** server-to-server copy. AzCopy is preinstalled in Cloud Shell.
   ```bash
   DKEY=$(az storage account keys list -g $RG -n $DST --query [0].value -o tsv)
   az storage container create --account-name $DST --account-key $DKEY -n docs-copy
   az storage container create --account-name $DST --account-key $DKEY -n docs-replica
   END=$(date -u -d "+2 hours" '+%Y-%m-%dT%H:%MZ')
   SRCSAS=$(az storage container generate-sas --account-name $SRC --account-key $KEY -n docs --permissions rl --expiry $END -o tsv)
   DSTSAS=$(az storage container generate-sas --account-name $DST --account-key $DKEY -n docs-copy --permissions acwl --expiry $END -o tsv)
   azcopy copy "https://$SRC.blob.core.windows.net/docs?$SRCSAS" \
               "https://$DST.blob.core.windows.net/docs-copy?$DSTSAS" --recursive
   ```
2. **Object replication** (asynchronous copy of block blobs between accounts):
   ```bash
   az storage account blob-service-properties update -g $RG -n $DST --enable-versioning true
   ```
   Portal → **destination or source** account → **Data management → Object replication → Create replication rules**:
   - Source `$SRC` / container `docs` → destination `$DST` / container `docs-replica`
   - Copy over: **Everything** (or "Only new objects")
3. Upload `new.txt` to `docs` on the source → after a minute or two it appears in `docs-replica`. Open the blob → **Object replication** status.

> 💡 Exam points:
> - Object replication needs **versioning on both** accounts and **change feed on the source**.
> - The destination container is **read-only** while the rule exists.
> - Object replication is **not** a replacement for GRS. It is container-level and asynchronous, and you choose the region.

✅ **Checkpoint:** AzCopy copied the container, and a new blob replicated automatically.

---

## Deliverables

- [ ] Blob soft delete, container soft delete, versioning and change feed enabled
- [ ] Previous version restored; deleted blob and container undeleted
- [ ] Lifecycle policy JSON applied
- [ ] Stored access policy SAS revoked (show the `AuthenticationFailed` output)
- [ ] AzCopy copy + object replication rule working

## Cleanup

```bash
az storage account delete -g $RG -n $SRC --yes
az storage account delete -g $RG -n $DST --yes
```

> Delete the object replication rule first (Portal → Object replication) so neither account is left with an orphaned policy.

## Reflection

1. Someone overwrote the monthly report yesterday. Which feature saves you: soft delete or versioning?
2. Why do you still need backups and RBAC if you already have soft delete?
3. When would you pick object replication over RA-GRS?

➡️ Next: [Lab 10 — Infrastructure as Code with Bicep](./10-Infrastructure-as-Code-Bicep.md)
