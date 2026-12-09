# Lab 13 — Secure Networking: Bastion, UDR, Private Endpoint & DNS (AZ-104)

**Time:** 75–90 minutes  
**Goal:** Reach a VM that has no public IP through Azure Bastion, steer traffic with a user-defined route, make a storage account private with a private endpoint and a private DNS zone, and add an internal load balancer.

**Exam domain:** Implement and manage virtual networking (15–20%)

## Prerequisites

- Lab 05 done (VNet, NSG, peering basics)
- Cloud Shell (Bash)

> 💰 Bastion **Developer** SKU is free but only in some regions. **Basic** is billed per hour. Delete Bastion as soon as you finish Part A.

```bash
RG=rg-lab-<yourname>
LOC=<region>
VNET=vnet-sec-<yourname>

az network vnet create -g $RG -n $VNET -l $LOC --address-prefixes 10.50.0.0/16 \
  --subnet-name snet-app --subnet-prefixes 10.50.1.0/24
az network vnet subnet create -g $RG --vnet-name $VNET -n snet-pe          --address-prefixes 10.50.2.0/24
az network vnet subnet create -g $RG --vnet-name $VNET -n AzureBastionSubnet --address-prefixes 10.50.0.0/26

az vm create -g $RG -n vm-sec-<yourname> --image Ubuntu2204 --size Standard_B1s \
  --vnet-name $VNET --subnet snet-app --public-ip-address "" \
  --admin-username azureuser --generate-ssh-keys --nsg-rule NONE
```

✅ The VM has **no public IP**, and the NSG has **no inbound SSH rule**.

---

## Part A — Azure Bastion (15 min)

**Option 1 — Developer SKU (free, if your region offers it):** VM → **Connect → Bastion** → **Deploy Bastion Developer**.

**Option 2 — Basic SKU:**

```bash
az network public-ip create -g $RG -n pip-bastion --sku Standard -l $LOC
az network bastion create -g $RG -n bas-lab-<yourname> -l $LOC \
  --vnet-name $VNET --public-ip-address pip-bastion --sku Basic    # ~5–10 min
```

1. VM → **Connect → Bastion** → username `azureuser` → **SSH Private Key from Local File**. Your key from Cloud Shell is `~/.ssh/id_rsa`: download it via Cloud Shell → *Manage files → Download*.
2. The SSH session opens in the **browser over 443**. The VM itself exposes nothing to the internet.

> 💡 Exam points:
> - Bastion needs a subnet named exactly **`AzureBastionSubnet`**, **/26 or larger** (Developer SKU needs no subnet).
> - **Standard/Premium** add native client, IP-based connect, shareable links and scaling.
> - Bastion is reached over **443** only.

✅ **Checkpoint:** You have a terminal on a VM with no public IP.

---

## Part B — User-defined route + Next hop (15 min)

1. Look at the system routes first:
   ```bash
   NIC=$(az vm show -g $RG -n vm-sec-<yourname> --query "networkProfile.networkInterfaces[0].id" -o tsv)
   az network nic show-effective-route-table --ids $NIC -o table
   ```
2. Create a route table that sends internet-bound traffic to a "firewall" (a pretend NVA at 10.50.3.4):
   ```bash
   az network route-table create -g $RG -n rt-app-<yourname> --disable-bgp-route-propagation true
   az network route-table route create -g $RG --route-table-name rt-app-<yourname> -n default-to-fw \
     --address-prefix 0.0.0.0/0 --next-hop-type VirtualAppliance --next-hop-ip-address 10.50.3.4
   az network vnet subnet update -g $RG --vnet-name $VNET -n snet-app --route-table rt-app-<yourname>
   ```
3. Check again with the effective routes and **Network Watcher → Next hop**:
   ```bash
   az network nic show-effective-route-table --ids $NIC -o table
   az network watcher show-next-hop -g $RG --vm vm-sec-<yourname> \
     --source-ip 10.50.1.4 --dest-ip 8.8.8.8
   ```
   → next hop type is now **VirtualAppliance 10.50.3.4** (state **Active**, source **User**).
4. Remove the association so later parts behave normally:
   ```bash
   az network vnet subnet update -g $RG --vnet-name $VNET -n snet-app --route-table ""
   ```

> 💡 Exam points:
> - For the same prefix, **User** routes beat **BGP**, which beats **System**.
> - The **longest prefix** always wins first.
> - A UDR on a **subnet** affects traffic **leaving** that subnet.
> - Hub-spoke traffic through an NVA also needs **IP forwarding** on the NVA's NIC.

✅ **Checkpoint:** Next hop showed your UDR; then you removed it.

---

## Part C — Private endpoint + private DNS for Storage (25 min)

```bash
ST=stpriv<yourname>01
az storage account create -g $RG -n $ST -l $LOC --sku Standard_LRS --kind StorageV2 --allow-blob-public-access false
ST_ID=$(az storage account show -g $RG -n $ST --query id -o tsv)

az network private-endpoint create -g $RG -n pe-$ST \
  --vnet-name $VNET --subnet snet-pe \
  --private-connection-resource-id $ST_ID --group-id blob --connection-name pec-$ST

az network private-dns zone create -g $RG -n privatelink.blob.core.windows.net
az network private-dns link vnet create -g $RG -n link-$VNET \
  --zone-name privatelink.blob.core.windows.net --virtual-network $VNET --registration-enabled false
az network private-endpoint dns-zone-group create -g $RG --endpoint-name pe-$ST -n default \
  --private-dns-zone privatelink.blob.core.windows.net --zone-name blob
```

1. **From Cloud Shell (internet):** `nslookup $ST.blob.core.windows.net` → resolves via `…privatelink…` to a **public IP**.
2. **From the VM (Bastion session):** `nslookup stpriv<yourname>01.blob.core.windows.net` → resolves to **10.50.2.x**.
3. Now close the public door:
   ```bash
   az storage account update -g $RG -n $ST --public-network-access Disabled
   ```
   Portal → storage account → **Containers**: from your laptop you now get an authorization/network error. Inside the VNet, the private IP still works.

> 💡 Exam points:
> - **Private endpoint** = a private IP for *one* resource, reachable from peered VNets and on-premises.
> - **Service endpoint** = an optimised route from a *subnet* to the whole service's public endpoint. It is free, but the resource is still public.
> - DNS is the usual failure point. The zone must be **linked** to every VNet that resolves the name.

✅ **Checkpoint:** Same name, two answers: a public IP from outside, a 10.50.2.x private IP from inside.

---

## Part D — Internal Standard Load Balancer (optional, 15 min)

```bash
az network lb create -g $RG -n ilb-lab-<yourname> --sku Standard \
  --vnet-name $VNET --subnet snet-app --private-ip-address 10.50.1.100 \
  --frontend-ip-name fe-internal --backend-pool-name be-app
az network lb probe create -g $RG --lb-name ilb-lab-<yourname> -n probe-80 --protocol Tcp --port 80
az network lb rule create -g $RG --lb-name ilb-lab-<yourname> -n rule-80 --protocol Tcp \
  --frontend-port 80 --backend-port 80 --frontend-ip-name fe-internal \
  --backend-pool-name be-app --probe-name probe-80
az network nic ip-config address-pool add -g $RG --lb-name ilb-lab-<yourname> --address-pool be-app \
  --nic-name $(basename $NIC) --ip-config-name ipconfigvm-sec-<yourname>
```

On the VM, `sudo apt-get install -y nginx` needs outbound internet access. New subnets are **private by default** (no default outbound access), so add a NAT gateway or just treat this part as a configuration exercise. Then open **Insights** for the LB and check the health probe status.

> 💡 Find the ip-config name with: `az network nic show --ids $NIC --query "ipConfigurations[].name"`.

✅ **Checkpoint:** An internal LB with frontend 10.50.1.100, a probe, a rule and a backend pool containing your VM.

---

## Deliverables

- [ ] SSH session through Bastion to a VM with no public IP
- [ ] Next hop output showing **VirtualAppliance** from your UDR
- [ ] `nslookup` screenshots: public IP outside vs private IP inside
- [ ] Storage account with public network access **Disabled**
- [ ] *(Optional)* Internal Standard LB configured

## Cleanup

```bash
az network bastion delete -g $RG -n bas-lab-<yourname>       # first: it's billed hourly
az network public-ip delete -g $RG -n pip-bastion
az network lb delete -g $RG -n ilb-lab-<yourname>
az vm delete -g $RG -n vm-sec-<yourname> --yes
az network private-endpoint delete -g $RG -n pe-$ST
az storage account delete -g $RG -n $ST --yes
az network private-dns zone delete -g $RG -n privatelink.blob.core.windows.net --yes
az network route-table delete -g $RG -n rt-app-<yourname>
```

Doing Lab 14 next? Skip the `az vm delete` line: Lab 14 Part D reuses this VM and VNet.

## Reflection

1. Bastion vs a jump box VM with a public IP: list two security wins.
2. A private endpoint works from VM A but not from a peered VNet. What's the first thing you check?
3. Why do new VNets now default to **private subnets**, and how do you give VMs outbound access?

➡️ Next: [Lab 14 — Log Analytics, KQL & Network Watcher](./14-Monitor-Log-Analytics-KQL-Network-Watcher.md)
