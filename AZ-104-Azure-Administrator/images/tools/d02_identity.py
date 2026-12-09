from svgkit import D


def entra():
    d = D("02-identity/entra-objects.svg", 1200, 520, "Microsoft Entra ID objects and how they reach Azure resources through RBAC")
    d.group(30, 30, 720, 460, "Microsoft Entra ID tenant", "purple")
    cards = [
        (60, 70, "Users", ["Members: cloud-only or synced", "Properties: dept, job title,", "usage location (for licenses)"]),
        (400, 70, "Groups", ["Security or Microsoft 365", "Assigned or Dynamic (P1)", "Use groups for RBAC + licenses"]),
        (60, 265, "Guests (B2B)", ["External people invited", "by email · UserType = Guest", "Review & remove when done"]),
        (400, 265, "Apps & workloads", ["Service principals", "Managed identities (no secrets)", "Used by pipelines & apps"]),
    ]
    for x, y, t, ls in cards:
        d.box(x, y, 320, 175, t, ls, "purple", ts=20, ls=15)
    d.person(105, 105, 0.8)
    d.person(445, 105, 0.7)
    d.person(470, 105, 0.7)
    d.person(105, 300, 0.8, "gray")
    d.text(390, 470, "Tenant settings: SSPR · MFA & Conditional Access · group-based licensing", 14, 600, "purple")
    d.arrow([(752, 200), (812, 200)], "blue", sw=3)
    d.box(815, 140, 160, 120, "Azure RBAC", ["role", "assignment"], "blue", ts=18)
    d.arrow([(977, 200), (1015, 200)], "blue", sw=3)
    d.box(1018, 110, 152, 180, "Azure", ["Mgmt groups", "Subscriptions", "Resource groups", "Resources"], "gray", ts=18, ls=14)
    d.box(790, 330, 380, 160, "Two different role systems", ["Entra roles (Global Admin, User Admin…)", "→ manage the directory",
                                                             "Azure roles (Owner, Contributor, Reader…)", "→ manage Azure resources"], "gold", ts=17, ls=15)
    return d


def rbac_assignment():
    d = D("02-identity/rbac-assignment.svg", 1200, 450, "Azure role assignment equals security principal plus role definition plus scope")
    specs = [(30, "purple", "WHO", "Security principal", ["User", "Group", "Service principal", "Managed identity"]),
             (435, "blue", "WHAT", "Role definition", ["Owner · Contributor · Reader", "User Access Administrator",
                                                      "Actions / NotActions", "DataActions (data plane)"]),
             (840, "teal", "WHERE", "Scope", ["Management group", "Subscription", "Resource group", "Single resource"])]
    for x, c, t, sub, ls in specs:
        d.box(x, 30, 330, 250, t, ls, c, ts=28, ls=16, sub=sub)
    d.plus(397, 160)
    d.plus(802, 160)
    for x in (195, 600, 1005):
        d.arrow([(x, 282), (x, 300), (600 + (x - 600) * 0.35, 300), (600 + (x - 600) * 0.35, 326)], "gray", sw=2.5)
    d.box(250, 330, 700, 100, "Role assignment", ["grp-web-devs  +  Contributor  +  rg-web-dev"], "navy", solid=True, ts=22, ls=18, mono=False)
    return d


def scope_inheritance():
    d = D("02-identity/rbac-scope-inheritance.svg", 1200, 540, "RBAC scope inheritance: assignments flow down and add up")
    d.group(30, 30, 770, 480, "Management group: mg-workloads", "gold")
    d.group(60, 80, 710, 410, "Subscription: sub-dev", "blue")
    d.group(90, 135, 320, 330, "rg-web-dev", "teal")
    d.group(430, 135, 310, 330, "rg-data-dev", "teal")
    for i, t in enumerate(["app-web-dev", "stwebdev", "vnet-dev"]):
        d.pill(250, 190 + i * 55, t, "gray", 15, solid=False, w=200)
    for i, t in enumerate(["sql-dev", "kv-dev"]):
        d.pill(585, 190 + i * 55, t, "gray", 15, solid=False, w=200)
    d.pill(620, 80, "Alex: Reader (assigned here)", "blue", 15)
    d.pill(250, 420, "Alex: Contributor", "green", 15)
    d.arrow([(620, 97), (620, 128)], "blue", dash=True)
    d.arrow([(500, 97), (300, 128)], "blue", dash=True)
    d.text(585, 360, ["Reader flows down", "from the subscription"], 14, 600, "blue")

    d.text(840, 60, "What can Alex do?", 22, 700, "ink", "start")
    rows = [("green", "rg-web-dev", "Read + create/change", "Contributor here + inherited Reader"),
            ("blue", "rg-data-dev", "Read only", "inherited Reader from sub-dev"),
            ("gray", "Other subscriptions", "Nothing", "no assignment = no access")]
    for i, (c, a, b, e) in enumerate(rows):
        y = 85 + i * 125
        d.box(830, y, 340, 108, a, [b, e], c, ts=18, ls=15)
    d.text(1000, 480, ["Access = union of all assignments.", "Only deny assignments & locks subtract."], 15, 600, "navy")
    return d


def governance_gates():
    d = D("02-identity/governance-gates.svg", 1200, 470, "Every Azure request passes Entra ID, RBAC, Azure Policy and resource lock checks")
    d.box(20, 140, 140, 140, "Your request", ["portal · CLI", "template"], "gray", ts=17, ls=14)
    gates = [("purple", "Entra ID", "Who are you?", ["sign-in + MFA"], "Not signed in / MFA"),
             ("blue", "Azure RBAC", "Are you allowed?", ["role at this scope"], "AuthorizationFailed"),
             ("teal", "Azure Policy", "Is this config OK?", ["Deny / Audit / Modify"], "RequestDisallowedByPolicy"),
             ("orange", "Resource lock", "Is it locked?", ["CanNotDelete / ReadOnly"], "ScopeLocked")]
    for i, (c, t, q, ls, fail) in enumerate(gates):
        x = 190 + i * 230
        d.box(x, 120, 205, 180, t, ls, c, ts=20, ls=14, sub=q)
        d.arrow([(x + 102, 302), (x + 102, 345)], "red", dash=True)
        d.rect(x, 350, 205, 56, "red")
        d.text(x + 102, 384, fail, 13 if len(fail) > 20 else 15, 700, "red", mono=True)
        prev = 160 if i == 0 else x - 25
        d.arrow([(prev + 2, 210), (x - 3, 210)], "green", sw=3)
    d.arrow([(1097, 210), (1122, 210)], "green", sw=3)
    d.check(1150, 210, r=22)
    d.text(1150, 255, "Done", 16, 700, "green")
    d.text(600, 60, "Every create / update / delete goes through the same gates", 20, 700, "navy")
    d.text(600, 448, "Tags never block anything: they organize and allocate cost (Policy can require them).", 16, 400, "muted")
    return d


def policy_flow():
    d = D("02-identity/azure-policy-flow.svg", 1200, 470, "Azure Policy: definition, initiative, assignment, evaluation and compliance with effects")
    steps = [(20, 200, "Definition", ["if: condition", "then: effect", "e.g. Require tag Env"], "teal"),
             (250, 200, "Initiative", ["Bundle of", "definitions", "e.g. Lab baseline"], "teal"),
             (480, 220, "Assignment", ["Scope: MG / sub / RG", "Parameters", "Exclusions"], "blue"),
             (730, 200, "Evaluation", ["On create/update", "+ full scan about", "every 24 hours"], "navy"),
             (960, 220, "Compliance", ["Compliant / Non-compliant", "Remediation task", "(Modify, DINE)"], "green")]
    for x, w, t, ls, c in steps:
        d.box(x, 50, w, 170, t, ls, c, ts=20, ls=15)
    d.arrow([(222, 135), (247, 135)], "gray", sw=3)
    d.arrow([(452, 135), (477, 135)], "gray", sw=3)
    d.arrow([(702, 135), (727, 135)], "gray", sw=3)
    d.arrow([(932, 135), (957, 135)], "gray", sw=3)
    d.arrow([(120, 222), (120, 250), (590, 250), (590, 224)], "teal", "or assign a single definition directly", dash=True,
            lpos=(355, 268))
    d.text(30, 330, "Effects", 20, 700, "ink", "start")
    effs = [("Deny", "red"), ("Audit", "gold"), ("AuditIfNotExists", "gold"), ("Append", "blue"), ("Modify", "blue"),
            ("DeployIfNotExists", "teal"), ("Disabled", "gray")]
    x = 130
    for e, c in effs:
        wpx = len(e) * 15 * 0.56 + 30
        d.pill(x + wpx / 2, 323, e, c, 15, w=wpx)
        x += wpx + 12
    d.box(30, 370, 1140, 80, "", ["Deny blocks the request  ·  Audit only reports  ·  Modify / DeployIfNotExists fix resources",
                                  "and need a managed identity on the assignment to run remediation"], "gray", ls=16)
    return d


def build():
    return [entra(), rbac_assignment(), scope_inheritance(), governance_gates(), policy_flow()]
