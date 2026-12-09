# Lab 12 — Containers: ACR, ACI & Container Apps (AZ-104)

**Time:** 45–60 minutes  
**Goal:** Create a private container registry, import an image, run it on Azure Container Instances, then on Azure Container Apps with ingress, revisions and scaling.

**Exam domain:** Deploy and manage compute resources (20–25%). "Create and configure containers"

## Prerequisites

- Cloud Shell (Bash); no local Docker needed
- Resource group `rg-lab-<yourname>`

```bash
RG=rg-lab-<yourname>
LOC=<region>
ACR=acrlab<yourname>01         # globally unique, letters + numbers only
```

---

## Part A — Azure Container Registry (10 min)

```bash
az acr create -g $RG -n $ACR --sku Basic -l $LOC
az acr import -n $ACR \
  --source mcr.microsoft.com/azuredocs/aci-helloworld:latest \
  --image hello/aci-helloworld:v1
az acr repository list -n $ACR -o table
az acr repository show-tags -n $ACR --repository hello/aci-helloworld -o table
```

Portal → registry → **Repositories** → open the tag → note the **digest** (`sha256:…`).

> 💡 Exam points:
> - SKUs: **Basic → Standard → Premium**. Only Premium has **geo-replication**, **private endpoints** and content trust.
> - The **admin user** is a shared credential. In production use **managed identity + AcrPull**.
> - `az acr build` (ACR Tasks) builds in the cloud with no local Docker.

✅ **Checkpoint:** Repository `hello/aci-helloworld` with tag `v1` exists in your registry.

---

## Part B — Run on Azure Container Instances (15 min)

For the lab, turn on the admin user so ACI can pull. Part D shows the managed-identity way.

```bash
az acr update -n $ACR --admin-enabled true
ACR_USER=$(az acr credential show -n $ACR --query username -o tsv)
ACR_PASS=$(az acr credential show -n $ACR --query "passwords[0].value" -o tsv)

az container create -g $RG -n aci-lab-<yourname> \
  --image $ACR.azurecr.io/hello/aci-helloworld:v1 \
  --registry-login-server $ACR.azurecr.io \
  --registry-username $ACR_USER --registry-password $ACR_PASS \
  --os-type Linux --cpu 1 --memory 1.5 \
  --ports 80 --ip-address Public --dns-name-label aci-lab-<yourname>

az container show -g $RG -n aci-lab-<yourname> --query "{fqdn:ipAddress.fqdn, state:instanceView.state}" -o table
```

1. Browse to the FQDN → "Welcome to Azure Container Instances!"
2. Logs and a shell:
   ```bash
   az container logs   -g $RG -n aci-lab-<yourname>
   az container exec   -g $RG -n aci-lab-<yourname> --exec-command "/bin/sh"   # type exit to leave
   ```
3. Portal → container group → **Containers** → Events / Logs / Connect.

> 💡 Exam points:
> - A **container group** is a set of containers that share a host, network and lifecycle (like a pod).
> - **Restart policy** can be `Always` / `OnFailure` / `Never`.
> - ACI is billed per second and has **no autoscale**.

✅ **Checkpoint:** The app answers at `http://aci-lab-<yourname>.<region>.azurecontainer.io`.

---

## Part C — Azure Container Apps (15 min)

```bash
az extension add --name containerapp --upgrade
az provider register -n Microsoft.App --wait
az provider register -n Microsoft.OperationalInsights --wait

az containerapp env create -g $RG -n cae-lab-<yourname> -l $LOC

az containerapp create -g $RG -n ca-lab-<yourname> \
  --environment cae-lab-<yourname> \
  --image $ACR.azurecr.io/hello/aci-helloworld:v1 \
  --registry-server $ACR.azurecr.io \
  --registry-username $ACR_USER --registry-password $ACR_PASS \
  --target-port 80 --ingress external \
  --min-replicas 0 --max-replicas 3 \
  --query properties.configuration.ingress.fqdn -o tsv
```

1. Open the HTTPS FQDN. Container Apps gives you TLS automatically.
2. **Scale rule:** Portal → container app → **Scale** (in some Portal versions, **Revisions and replicas**) → add an **HTTP scaling** rule with **10** concurrent requests.
3. **Revisions:** set **Revision mode = Multiple**, then create a new revision with an env var:
   ```bash
   az containerapp revision set-mode -g $RG -n ca-lab-<yourname> --mode multiple
   az containerapp update -g $RG -n ca-lab-<yourname> --set-env-vars RELEASE=v2
   az containerapp revision list -g $RG -n ca-lab-<yourname> -o table
   ```
   Portal → **Revisions** → split traffic **80 / 20** between the two revisions.
4. With `--min-replicas 0`, the app **scales to zero** when idle. The first request afterwards is a "cold start".

✅ **Checkpoint:** Two revisions with a traffic split; the scale rule is visible.

---

## Part D — Pull without passwords (optional, 10 min)

```bash
az acr update -n $ACR --admin-enabled false
az containerapp identity assign -g $RG -n ca-lab-<yourname> --system-assigned
PRINCIPAL=$(az containerapp show -g $RG -n ca-lab-<yourname> --query identity.principalId -o tsv)
az role assignment create --assignee $PRINCIPAL --role AcrPull \
  --scope $(az acr show -n $ACR --query id -o tsv)
az containerapp registry set -g $RG -n ca-lab-<yourname> --server $ACR.azurecr.io --identity system
```

✅ **Checkpoint:** The registry admin user is off and the app still pulls its image (create a new revision to prove it).

---

## Compare (write short answers)

| Need | ACI | Container Apps | AKS | App Service (container) |
| ---- | --- | -------------- | --- | ----------------------- |
| Quick one-off / batch job | | | | |
| HTTP microservices with scale-to-zero | | | | |
| Full Kubernetes control | | | | |
| Classic web app with slots | | | | |

## Deliverables

- [ ] ACR with an imported image (repository + tag)
- [ ] ACI running and reachable over HTTP, logs viewed
- [ ] Container App with HTTPS ingress, 2 revisions and a traffic split
- [ ] *(Optional)* Managed-identity pull with AcrPull
- [ ] Compare table filled in

## Cleanup

```bash
az container delete    -g $RG -n aci-lab-<yourname> --yes
az containerapp delete -g $RG -n ca-lab-<yourname> --yes
az containerapp env delete -g $RG -n cae-lab-<yourname> --yes
az acr delete -g $RG -n $ACR --yes
```

The Container Apps environment may have created a Log Analytics workspace (`workspace-…`). Delete it too if you don't need it for Lab 14.

## Reflection

1. Why is the ACR admin user a bad idea for production?
2. Which service would you choose for a nightly 10-minute data-processing job, and why?
3. What do **revisions** give you that a plain "redeploy" does not?

➡️ Next: [Lab 13 — Secure networking](./13-Networking-Bastion-UDR-Private-Endpoint.md)
