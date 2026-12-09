# Diagrams for the AZ-104 slides

Every picture in the slides is an **SVG** in this folder, one subfolder per module.
They are generated from Python so they share one style and are easy to change.

| Folder | Diagrams |
|--------|----------|
| `00-intro/` | course map with exam weights |
| `01-fundamentals/` | shared responsibility · resource hierarchy · regions & zones · cost management |
| `02-identity/` | Entra ID objects · RBAC assignment · scope inheritance · governance gates · Azure Policy flow |
| `03-storage/` | storage account · redundancy · access tiers & lifecycle · access methods · data protection · Azure Files identity |
| `04-compute/` | decision tree · VM anatomy · availability sets vs zones · scale sets · App Service plan · slots & networking · containers · ARM/Bicep |
| `05-networking/` | VNet & subnets · NSG processing · hub-spoke peering · private vs service endpoint · DNS · load-balancer options · LB anatomy · UDR · Bastion · hybrid & outbound |
| `06-monitor/` | Azure Monitor overview · alert flow · KQL pipeline · Network Watcher tools · backup vaults · Site Recovery |
| `07-playbook/` | troubleshooting ladder · capstone architecture |

## Change or add a diagram

1. Edit the matching file in `tools/` (`d01_intro_fundamentals.py` … `d06_monitor_playbook.py`).
   Shared drawing helpers (boxes, arrows, icons, colors) live in `tools/svgkit.py`.
2. Regenerate everything (Python 3, no extra packages):

   ```bash
   python images/tools/build_diagrams.py
   ```

3. Reference it from a slide (paths are relative to `Slides/`):

   ```markdown
   ![center w:1100 Short description of the picture](../images/05-networking/vnet-subnets.svg)
   ```

   `center` centers the image (style is in each deck's front matter); `w:` sets the width.
   The remaining alt text is read by screen readers.

## Exporting slides with the images

Marp needs `--allow-local-files` to embed local images in PDF/PPTX:

```bash
npx @marp-team/marp-cli Slides/05-Networking.md --allow-local-files -o Slides/05-Networking.pdf
npx @marp-team/marp-cli Slides/05-Networking.md --allow-local-files --pptx -o Slides/05-Networking.pptx
```

Facts in the diagrams were checked against Microsoft Learn (December 2026), including the
AZ-104 skills measured as of April 17, 2026.
