# Lab 11 — Compute: Scale Sets, Autoscale & App Service Slots (AZ-104)

**Time:** 60–75 minutes  
**Goal:** Deploy a zone-spread Flexible VM scale set with autoscale, manage VM disks, and run a blue/green release using App Service deployment slots.

**Exam domain:** Deploy and manage compute resources (20–25%)

## Prerequisites

- Lab 04 done (VM + App Service basics)
- Cloud Shell (Bash)
- Region with **availability zones** (e.g. East US, West Europe, Central India). Run `az vm list-skus -l <region> --size Standard_B1s -o table` to check zone support.

> 💰 Cost: 2 × B1s VMs + one **S1** App Service plan cost a few currency units per day. **Run the cleanup the same day.**

```bash
RG=rg-lab-<yourname>
LOC=<region>
```

---

## Part A — Flexible scale set across zones (15 min)

```bash
az vmss create -g $RG -n vmss-lab-<yourname> \
  --orchestration-mode Flexible \
  --image Ubuntu2204 --vm-sku Standard_B1s \
  --instance-count 2 --zones 1 2 3 \
  --admin-username azureuser --generate-ssh-keys \
  --load-balancer "" --public-ip-address ""
```

1. Portal → **vmss-lab-<yourname> → Instances**. Note which **zone** each VM is in.
2. Flexible mode creates **normal VM resources**, so they also appear in the RG list.
3. Scale out by hand:
   ```bash
   az vmss scale -g $RG -n vmss-lab-<yourname> --new-capacity 3
   az vm list -g $RG --query "[?contains(name,'vmss')].{name:name, zone:zones[0]}" -o table
   ```

> 💡 Exam points:
> - **Availability set**: fault + update domains inside one datacenter, 99.95 % SLA.
> - **Zones**: separate datacenters, 99.99 % SLA.
> - **Flexible VMSS**: mixes both models and is the default for new scale sets.

✅ **Checkpoint:** 3 instances spread across zones.

---

## Part B — Autoscale rules (15 min)

```bash
az monitor autoscale create -g $RG -n as-vmss-lab \
  --resource vmss-lab-<yourname> \
  --resource-type Microsoft.Compute/virtualMachineScaleSets \
  --min-count 1 --max-count 3 --count 2

az monitor autoscale rule create -g $RG --autoscale-name as-vmss-lab \
  --condition "Percentage CPU > 70 avg 5m" --scale out 1
az monitor autoscale rule create -g $RG --autoscale-name as-vmss-lab \
  --condition "Percentage CPU < 25 avg 10m" --scale in 1
```

1. Portal → scale set → **Scaling**. Review the profile, rules, min/max/default and the **Run history**.
2. After ~10 minutes of low CPU, the scale-in rule brings the count down toward **1**.
3. *(Optional)* Add a **schedule-based** profile, for example a minimum of 2 during office hours.

> 💡 Always pair a **scale-out** rule with a **scale-in** rule, and make the scale-in threshold clearly lower than the scale-out one so the set doesn't "flap".

✅ **Checkpoint:** Autoscale setting with both rules; run history shows at least one evaluation.

---

## Part C — Managed disks (10 min)

Use one of the scale set's VMs (any VM from Lab 04 also works):

```bash
VM=$(az vm list -g $RG --query "[?contains(name,'vmss')].name | [0]" -o tsv)
az vm disk attach -g $RG --vm-name $VM --name disk-data-lab --new --size-gb 8 --sku StandardSSD_LRS
az disk show -g $RG -n disk-data-lab --query "{size:diskSizeGb, sku:sku.name, state:diskState}"

# Grow it (Standard SSD supports expanding without downtime)
az disk update -g $RG -n disk-data-lab --size-gb 16
# Snapshot = point-in-time copy you can turn into a new disk
az snapshot create -g $RG -n snap-data-lab --source disk-data-lab --sku Standard_LRS
```

> 💡 Exam points:
> - Disks can **grow**, never **shrink**.
> - Changing the disk SKU, e.g. Standard SSD → Premium SSD, usually needs the VM **deallocated**.
> - Encryption at host and customer-managed keys are set **per disk**.
> - To move a VM to another region you use **Azure Resource Mover** or a snapshot copy, not a "move" between RGs.

✅ **Checkpoint:** A 16 GiB data disk is attached and a snapshot exists.

---

## Part D — App Service deployment slots (20 min)

Slots need **Standard (S1)** tier or higher.

```bash
az appservice plan create -g $RG -n asp-lab-<yourname>-s1 --sku S1 --is-linux
az webapp create -g $RG -p asp-lab-<yourname>-s1 -n app-lab-<yourname>-slots --runtime "NODE:20-lts"
az webapp deployment slot create -g $RG -n app-lab-<yourname>-slots --slot staging
```

1. Give each slot settings: one setting that **swaps** and one that is **sticky** (a slot setting):
   ```bash
   # production
   az webapp config appsettings set -g $RG -n app-lab-<yourname>-slots --settings APP_VERSION=v1
   az webapp config appsettings set -g $RG -n app-lab-<yourname>-slots --slot-settings DB_NAME=prod-db
   # staging
   az webapp config appsettings set -g $RG -n app-lab-<yourname>-slots --slot staging --settings APP_VERSION=v2
   az webapp config appsettings set -g $RG -n app-lab-<yourname>-slots --slot staging --slot-settings DB_NAME=staging-db
   ```
2. Browse both URLs: `https://app-lab-<yourname>-slots.azurewebsites.net` and `https://app-lab-<yourname>-slots-staging.azurewebsites.net`.
3. **Swap** staging → production:
   ```bash
   az webapp deployment slot swap -g $RG -n app-lab-<yourname>-slots --slot staging --target-slot production
   az webapp config appsettings list -g $RG -n app-lab-<yourname>-slots \
     --query "[?name=='APP_VERSION' || name=='DB_NAME']" -o table
   ```
   - `APP_VERSION` is now **v2** in production because it **moved with the swap**.
   - `DB_NAME` is still **prod-db** because it is **sticky to the slot**.
4. Portal → **Deployment slots** → set **Traffic %** for staging to **10** (testing in production / canary).
5. Swap back if you want a **rollback**: it's the same command.

✅ **Checkpoint:** You can explain why one setting moved and the other stayed.

---

## Part E — Scale, TLS & backup settings (5 min tour)

In the web app, open:

| Blade | What to notice |
| ----- | -------------- |
| **Scale out (App Service plan)** | Manual instance count vs **rules-based** vs **automatic** scaling |
| **Scale up** | Changing tier (B1 → S1 → P1v3) restarts the app's workers |
| **Configuration → General settings** | **HTTPS Only**, minimum TLS version |
| **Custom domains / Certificates** | Needs a domain you own; **free managed certificate** for custom domains |
| **Backups** | Automatic backups on Basic+; **custom** backups (to your own storage account) need **Standard+** |
| **Networking** | **VNet integration** = outbound; **private endpoint / access restrictions** = inbound |

---

## Deliverables

- [ ] Flexible VMSS with instances in different zones
- [ ] Autoscale setting with scale-out + scale-in rules
- [ ] Data disk expanded + snapshot created
- [ ] Slot swap demonstrated with a swapped vs a sticky setting
- [ ] Table in Part E reviewed

## Cleanup (same day!)

```bash
az monitor autoscale delete -g $RG -n as-vmss-lab
az vmss delete -g $RG -n vmss-lab-<yourname>
az snapshot delete -g $RG -n snap-data-lab
az disk delete -g $RG -n disk-data-lab --yes
az webapp delete -g $RG -n app-lab-<yourname>-slots
az appservice plan delete -g $RG -n asp-lab-<yourname>-s1 --yes
```

Check for leftover NICs, OS disks or NSGs from the scale set: `az resource list -g $RG -o table`.

## Reflection

1. Your app needs 99.99 % VM SLA. Which deployment model and how many instances?
2. Why is a slot swap safer than deploying straight to production?
3. Which settings should **always** be sticky (connection strings, feature flags…)?

➡️ Next: [Lab 12 — Containers: ACR, ACI & Container Apps](./12-Containers-ACR-ACI-Container-Apps.md)
