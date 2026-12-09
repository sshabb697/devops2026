# Lab 10 — Infrastructure as Code: ARM & Bicep (AZ-104)

**Time:** 45–60 minutes  
**Goal:** Read and change a Bicep file, preview with **what-if**, deploy with a parameter file, export an existing resource group as an ARM template, and decompile ARM JSON into Bicep.

**Exam domain:** Deploy and manage compute resources (20–25%). "Automate deployment of resources by using ARM templates or Bicep files"

## Prerequisites

- Cloud Shell (Bash). The `az` CLI there already includes Bicep (`az bicep version`).
- Resource group `rg-lab-<yourname>`
- Optional: VS Code + **Bicep** extension for IntelliSense

> Track B [Challenge 04](./Day1-Infrastructure-Challenges/challenge-04-arm-template.md) covers raw ARM JSON. This lab focuses on **Bicep** and on the exam tasks: interpret, modify, deploy, export, convert.

---

## Part A — Read a Bicep file (10 min)

```bash
mkdir -p ~/lab10 && cd ~/lab10
cat > main.bicep <<'EOF'
@description('3-11 lowercase letters/numbers, used as the storage name prefix')
@minLength(3)
@maxLength(11)
param prefix string

param location string = resourceGroup().location

@allowed([
  'Standard_LRS'
  'Standard_GRS'
])
param skuName string = 'Standard_LRS'

var storageName = '${prefix}${uniqueString(resourceGroup().id)}'

resource st 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageName
  location: location
  sku: {
    name: skuName
  }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
  }
}

output storageName string = st.name
output blobEndpoint string = st.properties.primaryEndpoints.blob
EOF
```

Answer before you deploy:

| Question | Your answer |
| -------- | ----------- |
| Which values **must** the deployer supply? | |
| What does `uniqueString(resourceGroup().id)` guarantee? | |
| What happens if someone passes `Premium_LRS`? | |
| Which property blocks anonymous blob access? | |

✅ **Checkpoint:** You can explain params, var, resource (`type@apiVersion`) and output.

---

## Part B — What-if, then deploy with a parameter file (10 min)

```bash
cat > main.bicepparam <<'EOF'
using './main.bicep'

param prefix = 'stbicep'
param skuName = 'Standard_LRS'
EOF

az deployment group what-if -g rg-lab-<yourname> --template-file main.bicep --parameters main.bicepparam
az deployment group create  -g rg-lab-<yourname> --template-file main.bicep --parameters main.bicepparam \
  --name lab10-v1 --query properties.outputs
```

Portal → `rg-lab-<yourname>` → **Settings → Deployments** → `lab10-v1` → look at **Inputs / Outputs / Template**.

✅ **Checkpoint:** What-if showed `+ Create`; the deployment outputs a storage name and blob endpoint.

---

## Part C — Modify and redeploy (idempotent) (10 min)

Add a blob container to the end of `main.bicep`:

```bash
cat >> main.bicep <<'EOF'

resource blobSvc 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' = {
  parent: st
  name: 'default'
}

resource reports 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  parent: blobSvc
  name: 'reports'
}
EOF
```

Change `skuName` to `Standard_GRS` in `main.bicepparam`, then:

```bash
az deployment group what-if -g rg-lab-<yourname> --template-file main.bicep --parameters main.bicepparam
az deployment group create  -g rg-lab-<yourname> --template-file main.bicep --parameters main.bicepparam --name lab10-v2
```

Look for the symbols: `+` create · `~` modify · `=` no change · `-` delete.

> 💡 Exam points: the default mode **Incremental** leaves resources that aren't in the template alone. **Complete** mode *deletes* RG resources that aren't in the template, so always run what-if first. Redeploying the same template is **idempotent**.

✅ **Checkpoint:** v2 deployment adds the `reports` container and changes the SKU (`~`) without recreating the account.

---

## Part D — Export & decompile (10 min)

1. Portal: `rg-lab-<yourname>` → **Automation → Export template** → see the generated ARM JSON (and Bicep tab, if shown) → **Download**.
2. CLI:
   ```bash
   az group export -n rg-lab-<yourname> > exported.json
   az bicep decompile --file exported.json      # creates exported.bicep
   head -40 exported.bicep
   ```
3. Compare `exported.bicep` with your hand-written `main.bicep`. Exports are **hardcoded**: no parameters, hard-coded names and lots of read-only properties. Treat an export as a starting point, not a finished template.
4. Convert the other way: `az bicep build --file main.bicep` → `main.json` (this is what ARM really receives).

✅ **Checkpoint:** You have `exported.json`, `exported.bicep` and `main.json`, and can explain which one you'd keep in Git.

---

## Part E — Portal custom deployment (5 min)

Portal → **Deploy a custom template** → **Build your own template in the editor** → **Load file** → `main.json` → fill the parameters → **Review + create**. The same template works from the Portal, CLI, PowerShell (`New-AzResourceGroupDeployment`) or a pipeline.

---

## Deliverables

- [ ] Table in Part A answered
- [ ] Deployments `lab10-v1` and `lab10-v2` visible in the RG
- [ ] What-if output saved, showing `+` and `~`
- [ ] `exported.bicep` produced by decompile

## Cleanup

```bash
az storage account delete -g rg-lab-<yourname> \
  -n $(az deployment group show -g rg-lab-<yourname> -n lab10-v2 --query properties.outputs.storageName.value -o tsv) --yes
```

## Reflection

1. Why is a **parameter file per environment** (dev/test/prod) better than editing the template?
2. When could **Complete** mode be dangerous in a shared resource group?
3. What would you add to make this template "production-ready" (diagnostics, locks, private endpoint…)?

➡️ Next: [Lab 11 — Scale sets & App Service slots](./11-Compute-Scale-Sets-and-App-Service-Slots.md)
