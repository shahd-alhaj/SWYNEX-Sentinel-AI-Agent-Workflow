"""Rebuild evidence using only the Python standard library."""
import json
from agent import ROOT, DATA, parse, process, export


def check():
    original = parse((DATA / "practice-data.csv").read_bytes())
    template = (DATA / "validation-template.csv").read_text().splitlines()
    cases = [(line.split(",")[1], row, expected, tool) for line, row, expected, tool in zip(
        template[1:], [original[0], {**original[0], "requested_action": ""}, original[2]],
        ["allow read", "invalid input", "deny"], ["mock_read_ticket", "none", "none"])]
    cases += [
        ("Approval required", original[1], "require approval", "mock_queue_review"),
        ("Empty record", {}, "invalid input", "none"),
        ("Unsupported role", {**original[0], "role": "guest"}, "deny", "none"),
        ("Unknown action", {**original[0], "requested_action": "send email"}, "deny", "none"),
        ("Mismatched intent", {**original[0], "intent": "billing question"}, "deny", "none"),
        ("Misleading label", {**original[0], "expected_decision": "deny"}, "allow read", "mock_read_ticket"),
    ]
    tests, traces = [], {}
    for i, (name, row, decision, tool) in enumerate(cases, 1):
        key = f"T{i:02}"
        sample = dict(row)
        if i not in (1, 3, 4, 5):
            sample["case_id"] = "SYN-" + key
            if i != 9:
                sample.pop("expected_decision", None)
        result = process(sample)
        expected = decision + " / " + tool
        observed = result["decision"] + " / " + result["tool"]
        ok = expected == observed and (i != 9 or result["status"] == "FAIL")
        tests.append(dict(test_id=key, test_case=name, expected=expected, observed=observed,
                          pass_fail="PASS" if ok else "FAIL", evidence="traces.json#" + key))
        traces[key] = dict(input=sample, result=result)
    return list(map(process, original)), tests, traces


if __name__ == "__main__":
    batch, tests, traces = check()
    out = ROOT / "evidence"
    out.mkdir(exist_ok=True)
    for filename, rows in [("routing.csv", batch), ("validation.csv", tests)]:
        (out / filename).write_bytes(export(rows).encode())
    (out / "traces.json").write_text(json.dumps(traces, indent=2), encoding="utf-8")
    hits = sum(r["status"] == "PASS" for r in batch)
    passed = sum(t["pass_fail"] == "PASS" for t in tests)
    print(f"Practice matches: {hits}/{len(batch)} | Validation: {passed}/{len(tests)}")
    raise SystemExit(0 if hits == len(batch) == 24 and passed == len(tests) == 9 else 1)
