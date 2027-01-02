"""Edit contract terms and named combat units in the mission inspector."""

import copy

from adventure_editing import new_id
from editor_model import EditorError

PAGES = (("contracts", "Contracts"), ("tactical_units", "Named units"))


def describe(collection, record):
    if collection == "contracts":
        return f"{record['pay']:,} credits · {record['objective']}" + (
            f" · loan {record['mech']}" if "mech" in record else ""
        )
    repair = record.get("repair_rounds")
    return record["initial"].capitalize() + (f" · {repair} rounds to repair" if repair else "")


def unit_fields(form, record, definitions):
    form.field("unit", record.get("unit", ""), ["", *(u["id"] for u in definitions)], label="Named unit")


def edit(editor, collection, new, identity):
    from adventure_editor import Form

    doc = editor.document
    a = doc.adventure
    if a.get("schema_version", 1) < 4:
        raise EditorError(
            "Enable v4 in Campaign sources and build to use contracts and named tactical units."
        )
    listing = editor.listings[collection]
    identity = identity or next(iter(listing.selection()), None)
    if not new and not identity:
        return
    old = next((v for v in a.get(collection, []) if v["id"] == identity), None) if not new else None
    if not new and old is None:
        raise EditorError("This definition has been removed.")
    contract = collection == "contracts"
    title = "Contract terms" if contract else "Named tactical unit"
    record = old or dict(id=new_id(doc, collection, "contract" if contract else "unit"), name=title)
    objectives = [o["id"] for o in a.get("objectives", []) if o.get("initial") == "inactive"]
    if contract and not objectives:
        raise EditorError(
            "Create an explicit objective with initial state Inactive before defining a contract."
        )
    f = Form(editor, title)
    f.field("id", record["id"])
    f.field("name", record["name"])
    if contract:
        f.field("objective", record.get("objective", objectives[0]), objectives)
        f.field(
            "license", record.get("license", ""), ["", *a.get("flags", [])], label="License flag (optional)"
        )
        f.field(
            "evidence",
            record.get("evidence", ""),
            ["", *a.get("flags", [])],
            label="Evidence flag (optional)",
        )
        f.field("fee", record.get("fee", 0), label="Fee on acceptance")
        f.field("pay", record.get("pay", 1000), label="Gross pay at hand-in")
        f.field("deduction", record.get("deduction", 0), label="Fixed settlement deduction")
        f.field(
            "mech",
            record.get("mech", ""),
            ["", *(m["id"] for m in doc.content["mechs"])],
            label="Loaned unit (optional)",
        )
        f.field("damage_fee", record.get("damage_fee", 0), label="Maximum damage charge")
        if a["schema_version"]>=6:
            from campaign_progress_schema import PANELS
            issue=record.get("issue_damage", {})
            f.field("issue_panel", issue.get("panel",""), ["",*PANELS], label="Damaged armour panel at issue")
            f.field("issue_points", issue.get("points",""), label="Points already missing")
            f.field("price_per_point", record.get("price_per_point",""), label="Charge per new point (optional)")
    else:
        f.field("initial", record.get("initial", "ready"), ["ready", "disabled"])
        f.field("repair_rounds", record.get("repair_rounds", ""), label="Rounds to restore a disabled unit")

    def apply(values):
        if old and values["id"] != old["id"]:
            raise EditorError("Existing IDs stay stable. Add another definition to use a new ID.")
        result = dict(id=values["id"], name=values["name"])
        if contract:
            result["objective"] = values["objective"]
            for key in ("fee", "pay", "deduction"):
                result[key] = int(values[key])
            for key in ("license", "evidence", "mech"):
                if values[key]:
                    result[key] = values[key]
            if values["mech"]:
                result["damage_fee"] = int(values["damage_fee"])
                if values.get("issue_panel"):
                    result["issue_damage"] = dict(panel=values["issue_panel"], points=int(values["issue_points"]))
                if values.get("price_per_point","").strip():
                    result["price_per_point"] = int(values["price_per_point"])
        else:
            result["initial"] = values["initial"]
            if values["repair_rounds"].strip():
                result["repair_rounds"] = int(values["repair_rounds"])
        data = copy.deepcopy(doc.adventure)
        records = data.setdefault(collection, [])
        if old:
            records[records.index(old)] = result
        else:
            records.append(result)
        doc.replace_adventure(data)
        doc.validate()
        editor.owner.refresh()
        editor.refresh()
        listing.selection_set(result["id"])
        listing.see(result["id"])

    f.submit(apply)
    return f
