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
footer: Azure Administrator (AZ-104) | 05 Networking
---

# Module 05
## Networking

Make connectivity work — and keep the wrong traffic out

---

# Tickets this module prevents

- “App works on my VM but not from the office”
- “We opened port 22 to * and got scanned”
- “Dev and Prod VNets need to talk privately”
- “Storage should not be on the public internet”
- “Website is slow / only one VM — need a load balancer”
- “The new VM can't reach the internet” (private subnets!)

---

# VNet & subnets (your private space in Azure)

![center w:1100 VNet with app, data, Bastion and gateway subnets](../images/05-networking/vnet-subnets.svg)

---

# IP addresses

| Type | Facts |
|------|-------|
| **Private IP** | From the subnet range; *Dynamic* (default) or *Static*; stays while the NIC exists |
| **Public IP** | **Standard SKU** only (Basic retired 30 Sep 2025); always static; zone-redundant or zonal |
| Secure by default | Standard public IPs are **closed** inbound until an NSG allows traffic |
| **Public IP prefix** | A contiguous block of public IPs, e.g. for allow-listing |

Attach public IPs to: VM NIC, Load Balancer frontend, NAT gateway, Bastion, VPN gateway, App Gateway, Firewall.

---

# NSG — your cloud firewall rules

![center w:1100 NSG processing order, priorities and default rules](../images/05-networking/nsg-processing.svg)

---

# NSG + ASG in practice

- Attach NSG to the **subnet** (common) and/or the **NIC**
- **Application security group** (ASG) = name a set of NICs (`asg-web`, `asg-db`) → rules read like intent:
  *Allow `asg-web` → `asg-db` on 1433*
- **Effective security rules** (NIC → Help) show the merged result of subnet + NIC NSGs
- **IP flow verify** (Network Watcher) answers “would this packet be allowed?”

```bash
az network nsg rule create -g rg-lab --nsg-name nsg-app -n Allow-HTTPS --priority 100 \
  --direction Inbound --access Allow --protocol Tcp --destination-port-ranges 443 \
  --source-address-prefixes Internet
```

---

# Safe defaults for labs & Prod

- Don’t expose RDP/SSH to `Any` / `0.0.0.0/0`
- Open only the app ports you need
- Prefer Bastion or VPN for admin
- Document temporary “allow my IP” rules — and remove them

---

# Azure Bastion

![center w:1100 Browser RDP and SSH through Azure Bastion to VMs without public IPs](../images/05-networking/azure-bastion.svg)

---

# Peering — connect VNets privately

![center w:1100 Hub and spoke peering is not transitive](../images/05-networking/hub-spoke-peering.svg)

---

# Peering settings you'll see

| Setting | Meaning |
|---------|---------|
| Allow traffic to remote VNet | Basic connectivity (on by default) |
| Allow forwarded traffic | Accept traffic not originating in the peer (needed for NVA / firewall routing) |
| Allow gateway transit | **Hub** shares its VPN/ExpressRoute gateway |
| Use remote gateways | **Spoke** uses the hub's gateway |

Peering status must be **Connected** on both sides. Address spaces must not overlap.

---

# User-defined routes (UDR)

![center w:1100 Route table sends subnet traffic through Azure Firewall](../images/05-networking/user-defined-routes.svg)

---

# Reaching PaaS privately

![center w:1100 Public endpoint vs service endpoint vs private endpoint](../images/05-networking/private-endpoint-vs-service-endpoint.svg)

---

# Service endpoint vs private endpoint

| | Service endpoint | Private endpoint |
|-|------------------|------------------|
| Where it lives | Setting on a **subnet** | A **NIC with a private IP** in your subnet |
| PaaS address | Still the public endpoint | Private IP (10.x) |
| Reach from on-prem / peered VNets | No | **Yes** |
| DNS | No change | **Private DNS zone** (`privatelink.*`) required |
| Cost | Free | Hourly + per-GB |

Prod habit: **private endpoint + disable public network access** for sensitive data.

---

# DNS (enough for daily work)

![center w:1100 Azure DNS public zones versus Private DNS zones](../images/05-networking/azure-dns.svg)

---

# DNS troubleshooting

- Wrong DNS = “connected but name doesn’t resolve” — very common
- From a VM: `nslookup stlabalex.blob.core.windows.net` → should return **10.x** if you use a private endpoint
- Private DNS zone must be **linked** to the VNet the client uses
- Custom DNS servers (e.g. AD DCs) must **forward** to `168.63.129.16` to resolve private zones
- Changed VNet DNS servers? **Restart the VMs** (or renew DHCP) to pick it up

---

# Spreading traffic — pick the right balancer

![center w:1080 Front Door, Traffic Manager, Application Gateway and Load Balancer by scope and layer](../images/05-networking/load-balancing-options.svg)

---

# Azure Load Balancer — how it works

![center w:1100 Frontend, rules, probe and backend pool, with a troubleshooting checklist](../images/05-networking/load-balancer-anatomy.svg)

---

# Public vs internal load balancer

| | Public LB | Internal LB |
|-|-----------|-------------|
| Frontend | Public IP (Standard) | Private IP in a subnet |
| Typical use | Internet → web tier | Web tier → app/DB tier; on-prem → Azure |
| Outbound internet | Outbound rules possible | None — add a NAT gateway |

- **Session persistence:** None (5-tuple, default) · Client IP · Client IP + protocol
- **HA ports** (internal only): one rule for all ports — used for NVAs
- Basic Load Balancer was **retired 30 Sep 2025** → Standard only

---

# Hybrid and outbound connectivity

![center w:1100 VPN vs ExpressRoute, and NAT gateway for outbound internet](../images/05-networking/hybrid-and-outbound.svg)

---

# Demo (25 min)

1. Create VNet with `snet-app` + `snet-data` + `AzureBastionSubnet`
2. VM in `snet-app` (no public IP); NSG + ASG; connect via **Bastion**
3. Second VNet → **peer** → ping across private IPs
4. Storage account → **private endpoint** + private DNS zone → `nslookup` from the VM
5. Two VMs behind an internal **Standard Load Balancer**; stop nginx on one → watch the probe
6. Network Watcher → **IP flow verify** and **Next hop**

---

# Scenarios — troubleshoot order

> “VM cannot reach Azure SQL / storage”

1. NSG effective rules (outbound on the VM side)?
2. Correct subnet / **route** (UDR to a firewall that blocks it?)
3. Public firewall on the PaaS service?
4. Private endpoint + **DNS** correct (does the name resolve to 10.x)?
5. App using the right hostname and credentials?

---

# Exam focus (AZ-104)

**Virtual networks**
- ☐ VNets & subnets · peering · public IPs · user-defined routes · troubleshoot connectivity

**Secure access**
- ☐ NSGs & ASGs · evaluate effective security rules · Azure Bastion · service endpoints · private endpoints

**Name resolution & load balancing**
- ☐ Azure DNS · internal or public load balancer · troubleshoot load balancing

---

# Summary

- Design VNets/subnets on purpose; ranges never overlap
- NSG = allow what you need, nothing else; check **effective rules**
- Peering is not transitive; UDRs steer traffic through firewalls
- Private endpoints + private DNS for sensitive PaaS
- Standard LB: frontend → rule → probe → pool; probe health first when troubleshooting

---

# Next

➡️ **Module 06 — Monitor & Protect** · lab: **[Lab 05](../Labs/05-Networking-VNet-NSG-Peering.md)** · AZ-104 deep dive: [Lab 13](../Labs/13-Networking-Bastion-UDR-Private-Endpoint.md)

See problems early · recover when things go wrong
