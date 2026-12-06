# -*- coding: utf-8 -*-
"""Ordena el tablero de GitHub Projects de Código Abierto a partir de los issues.

Reglas (igual que el tablero de Vuelto):
  - Solo issues: las tarjetas de PR se quitan (el PR se ve dentro de su issue).
  - Issue cerrado                                  -> Done
  - Issue abierto con un PR abierto que lo cierra  -> In Progress
  - Issue abierto en el milestone del sprint actual -> Todo
  - Cualquier otro issue abierto                   -> Backlog

El sprint actual es el milestone abierto con la fecha de fin más próxima.

Variables: PROJECT_TOKEN (token clásico SOLO con el permiso `project`; el repo es
público y no necesita `repo`. DT-9),
PROJECT_OWNER, PROJECT_NUMBER, GITHUB_REPOSITORY (owner/repo).
Solo usa la librería estándar.
"""
import json
import os
import sys
import urllib.request

API = "https://api.github.com/graphql"


def estado_deseado(issue, sprint_actual):
    """Columna que le toca a un issue. Función pura para poder testearla."""
    if issue["state"] == "CLOSED":
        return "Done"
    prs = issue.get("prs_abiertos", 0)
    if prs:
        return "In Progress"
    if sprint_actual and issue.get("milestone") == sprint_actual:
        return "Todo"
    return "Backlog"


def sprint_actual_de(milestones):
    """Milestone abierto con la fecha de fin más cercana (o None)."""
    abiertos = [m for m in milestones if m.get("state") == "OPEN"]
    con_fecha = sorted((m for m in abiertos if m.get("dueOn")), key=lambda m: m["dueOn"])
    if con_fecha:
        return con_fecha[0]["title"]
    return abiertos[0]["title"] if abiertos else None


def gql(token, query, **variables):
    datos = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(API, data=datos, headers={
        "Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.load(r)
    if resp.get("errors"):
        raise SystemExit(f"Error de GitHub: {resp['errors']}")
    return resp["data"]


Q_PROYECTO = """
query($owner:String!, $num:Int!, $cursor:String) {
  user(login:$owner) { projectV2(number:$num) {
    id
    field(name:"Status") { ... on ProjectV2SingleSelectField { id options { id name } } }
    items(first:100, after:$cursor) {
      pageInfo { hasNextPage endCursor }
      nodes { id
        fieldValueByName(name:"Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
        content { __typename
          ... on Issue { id number repository { nameWithOwner } }
          ... on PullRequest { id number repository { nameWithOwner } } } } } } }
}"""

Q_ISSUES = """
query($owner:String!, $name:String!, $cursor:String) {
  repository(owner:$owner, name:$name) {
    milestones(first:50, states:[OPEN, CLOSED]) { nodes { title state dueOn } }
    issues(first:100, after:$cursor) {
      pageInfo { hasNextPage endCursor }
      nodes { id number state milestone { title }
        closedByPullRequestsReferences(first:10, includeClosedPrs:false) { nodes { state } } } } }
}"""

M_AGREGAR = """mutation($p:ID!, $c:ID!) { addProjectV2ItemById(input:{projectId:$p, contentId:$c}) { item { id } } }"""
M_QUITAR = """mutation($p:ID!, $i:ID!) { deleteProjectV2Item(input:{projectId:$p, itemId:$i}) { deletedItemId } }"""
M_ESTADO = """mutation($p:ID!, $i:ID!, $f:ID!, $o:String!) {
  updateProjectV2ItemFieldValue(input:{projectId:$p, itemId:$i, fieldId:$f, value:{singleSelectOptionId:$o}}) { projectV2Item { id } } }"""


def main():
    token = os.environ.get("PROJECT_TOKEN")
    if not token:
        print("::warning::Falta el secreto PROJECT_TOKEN (token clásico con permisos project y repo). "
              "El tablero no se actualizó.")
        return 0
    owner_p = os.environ.get("PROJECT_OWNER", "AlonsoLS04")
    numero = int(os.environ.get("PROJECT_NUMBER", "4"))
    repo = os.environ["GITHUB_REPOSITORY"]
    owner_r, nombre = repo.split("/")

    # Proyecto e items actuales
    items, cursor, proyecto = [], None, None
    while True:
        p = gql(token, Q_PROYECTO, owner=owner_p, num=numero, cursor=cursor)["user"]["projectV2"]
        proyecto = proyecto or p
        items += p["items"]["nodes"]
        if not p["items"]["pageInfo"]["hasNextPage"]:
            break
        cursor = p["items"]["pageInfo"]["endCursor"]
    pid, campo = proyecto["id"], proyecto["field"]
    opciones = {o["name"]: o["id"] for o in campo["options"]}
    faltan = {"Backlog", "Todo", "In Progress", "Done"} - set(opciones)
    if faltan:
        raise SystemExit(f"Al campo Status del tablero le faltan las columnas: {sorted(faltan)}")

    # Issues del repo
    issues, cursor, milestones = [], None, []
    while True:
        r = gql(token, Q_ISSUES, owner=owner_r, name=nombre, cursor=cursor)["repository"]
        milestones = r["milestones"]["nodes"]
        for n in r["issues"]["nodes"]:
            issues.append({
                "id": n["id"], "number": n["number"], "state": n["state"],
                "milestone": (n["milestone"] or {}).get("title"),
                "prs_abiertos": sum(1 for x in n["closedByPullRequestsReferences"]["nodes"] if x["state"] == "OPEN"),
            })
        if not r["issues"]["pageInfo"]["hasNextPage"]:
            break
        cursor = r["issues"]["pageInfo"]["endCursor"]
    sprint = sprint_actual_de(milestones)
    print(f"Sprint actual: {sprint or '(ninguno)'} · {len(issues)} issues · {len(items)} tarjetas")

    # 1) Quitar tarjetas de PR de este repo
    por_issue = {}
    for it in items:
        c = it.get("content") or {}
        if c.get("repository", {}).get("nameWithOwner", "").lower() != repo.lower():
            continue
        if c.get("__typename") == "PullRequest":
            gql(token, M_QUITAR, p=pid, i=it["id"])
            print(f"  quitada la tarjeta del PR #{c['number']}")
        elif c.get("__typename") == "Issue":
            por_issue[c["number"]] = it

    # 2) Agregar los issues que faltan y poner cada uno en su columna
    for iss in sorted(issues, key=lambda i: i["number"]):
        it = por_issue.get(iss["number"])
        actual = ((it or {}).get("fieldValueByName") or {}).get("name")
        if it is None:
            it = {"id": gql(token, M_AGREGAR, p=pid, c=iss["id"])["addProjectV2ItemById"]["item"]["id"]}
            print(f"  agregado #{iss['number']}")
        deseado = estado_deseado(iss, sprint)
        if actual != deseado:
            gql(token, M_ESTADO, p=pid, i=it["id"], f=campo["id"], o=opciones[deseado])
            print(f"  #{iss['number']}: {actual or '—'} → {deseado}")
    print("Tablero al día.")


if __name__ == "__main__":
    sys.exit(main())
