# Sentinel AI | Local support triage

SWYNEX • Agentic AI Development • Task 02 • Shahd Alhaj

This Python workflow evaluates structured support requests against an explicit policy. It can simulate a ticket read, simulate a referral for approval, or stop without calling a tool. All cases are fictional. No credentials, remote services or real account actions are involved.

## Run locally

Use Python 3.11 or 3.12. Extract the ZIP first. On Windows, double-click **Start.bat** with the Python launcher installed. The launcher creates a local virtual environment, installs Streamlit on first use, checks the supplied cases and starts the UI. Keep the console open. If prompted for a Streamlit email, press Enter to skip. Open http://127.0.0.1:8501 if necessary. Stop with Ctrl+C.

Manual alternative from the project folder in a fresh virtual environment:

```sh
python -m pip install -r requirements.txt
python run_validation.py
python -m streamlit run app.py --server.address 127.0.0.1
```

The validation command alone needs only standard Python. It regenerates the three files in evidence/ and exits nonzero on any failed check. Network access is only needed to install dependencies.

## From original input to evidence

1. data/practice-data.csv contains the unchanged 24 supplied records. The supplied dictionary, JSON example and blank validation template are retained alongside it. Filenames omit the download counters. The CSV is authoritative. The JSON is an alternate example, not additional cases.
2. agent.py parses an in-memory working copy. Each case_id remains text. intent describes the request, requested_action identifies the operation and role is the claimed user role. The router receives only these four fields. Missing or blank values stop processing for that record without a tool.
3. Check the role against agent, owner and requester. All three share the same outcomes in the sample. The router uses the following explicit rules.

| Intent | Action | Decision | Simulated effect |
|---|---|---|---|
| password reset | read ticket | allow read | Return a synthetic ticket message |
| billing question | change plan | require approval | Return a pending review message without changing the plan |
| any | delete account | deny | No tool call |

4. Unrecognized roles, unsupported actions and inconsistent pairs are denied. These conservative defaults and the invalid-input outcome are design assumptions. Values are case-sensitive. The earlier task source was unavailable, so this baseline was reconstructed from the supplied cases as permitted by the guide.
5. Compare the decision with expected_decision only after routing. A missing label yields UNSCORED. evidence/routing.csv records the inputs, decision, explanation, tool, output, label and match status. CSV exports prefix formula-like text with an apostrophe for spreadsheet safety.
6. evidence/validation.csv uses the supplied test layout. Each evidence reference identifies a key in evidence/traces.json with the exact input and observed result. T01, T03 and T04 use supplied rows. T02 and T05–T09 are synthetic. T09 intentionally supplies a wrong label. Its inner comparison must fail for the independence check to pass.

## Results and demo

The reference run matched 24/24 labels across eight reads, eight approval referrals and eight denials. All nine validation checks passed. These results describe the provided examples and test cases only.

- **Dashboard** shows the active batch and a filterable session audit log. Export before refreshing the browser.
- **Agent Simulator** lets you try all three actions and an empty action. Select an explicit intent to test a mismatch. The demo preset fills the matching intent only when selected.
- **Batch Processing** accepts synthetic UTF-8 CSVs up to 1 MB with the original headers and optional label column. A malformed header or extra column rejects the batch. Run without an upload to restore the supplied data.
- **Validation Center** reruns fixed checks independently of uploads. Inspect T02, T03 and T09 to see the safeguards.

## Scope

This is a deterministic exercise with a small, repetitive dataset. It does not infer intent from free text, authenticate roles, persist approvals or train a model. Session logs are temporary. Use only synthetic practice inputs without personal information.

Run `python test_ui.py` from this directory after installation to exercise the four views using Streamlit AppTest.
