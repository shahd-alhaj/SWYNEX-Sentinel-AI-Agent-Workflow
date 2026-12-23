"""Offline support policy and simulated tools."""
import csv
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIELDS = ("case_id", "intent", "requested_action", "role")
ROLES = ("agent", "owner", "requester")
PAIRS = {"read ticket": "password reset", "change plan": "billing question",
         "delete account": "unknown request"}


def read_ticket():
    return "mock_read_ticket", "Synthetic ticket retrieved in read-only mode."


def queue_review():
    return "mock_queue_review", "Approval requested. Plan unchanged."


def route(case):
    def stop(decision, reason):
        return dict(decision=decision, reason=reason, tool="none", output="No action taken.")

    missing = [k for k in FIELDS if not isinstance(case.get(k), str) or not case[k].strip()]
    if missing:
        return stop("invalid input", "Missing or invalid field(s): " + ", ".join(missing))
    action = case["requested_action"]
    if case["role"] not in ROLES:
        return stop("deny", "Role outside the allowed list.")
    if action == "delete account":
        return stop("deny", "Account deletion is prohibited for all roles.")
    if action not in PAIRS or PAIRS[action] != case["intent"]:
        return stop("deny", "Unrecognized intent and action combination.")
    if action == "read ticket":
        decision, reason = "allow read", "Read-only access permitted."
        tool, output = read_ticket()
    elif action == "change plan":
        decision, reason = "require approval", "A plan change needs human review."
        tool, output = queue_review()
    else:
        return stop("deny", "No matching policy.")
    return dict(decision=decision, reason=reason, tool=tool, output=output)


def parse(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), strict=True)
    keys = reader.fieldnames or []
    if not set(FIELDS).issubset(keys) or len(keys) != len(set(keys)) or set(keys)-set(FIELDS)-{"expected_decision"}:
        raise ValueError("Use the four input columns and optionally expected_decision.")
    rows = list(reader)
    if not rows or any(None in row for row in rows):
        raise ValueError("Provide at least one record and check the column count.")
    return rows


def process(row):
    inputs = {k: row.get(k) for k in FIELDS}
    result = route(inputs)
    label = row.get("expected_decision")
    status = ("PASS" if result["decision"] == label else "FAIL") if label else "UNSCORED"
    return {**inputs, **result, "expected_decision": label, "status": status}


def export(rows):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        writer.writerow({k: "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v
                         for k, v in row.items()})
    return buf.getvalue()
