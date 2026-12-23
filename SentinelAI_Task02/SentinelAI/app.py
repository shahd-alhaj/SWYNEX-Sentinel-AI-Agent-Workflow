import csv
import json
import streamlit as st
from agent import PAIRS, ROLES, DATA, parse, process, export
from run_validation import check

st.set_page_config(page_title="Sentinel AI · Support triage", page_icon="🛡️", layout="wide")
st.markdown("""<style>
.block-container{max-width:1160px;padding:3.8rem 2rem}
[data-testid=stHeader]{background:transparent}
.hero{background:linear-gradient(110deg,#102c3b,#105650);color:white;padding:24px 30px;border-radius:18px;margin-bottom:18px}
.hero b{letter-spacing:2px;font-size:11px;color:#86edd0}
.hero h1{color:white;padding:7px 0;font-size:34px;letter-spacing:-1px}
.hero div{color:#d1e6e5;font-size:15px}
.card{padding:17px 20px;border:1px solid #dfe7eb;border-radius:15px;background:white;font-size:14px;font-weight:600}
.card strong{display:block;font-size:32px;line-height:1.45}
.card span{font-size:12px;color:#607480;font-weight:400}
h3{letter-spacing:-.5px}
</style>""", unsafe_allow_html=True)
state = st.session_state
if "batch" not in state:
    state.batch, state.tests, state.traces = check()
    state.source = "practice-data.csv"
    state.audit = list(state.batch)
st.markdown("""<div class="hero"><b>◈ &nbsp; SENTINEL AI &nbsp; / &nbsp; LOCAL SANDBOX</b>
<h1>Support triage</h1><div>Inspect requests, simulate tool calls and verify routing decisions.</div></div>""", unsafe_allow_html=True)
pages = ["Dashboard", "Agent Simulator", "Batch Processing", "Validation Center"]
page = st.radio("Workspace", pages, horizontal=True, label_visibility="collapsed")
rows = state.batch
colors = {"allow read":"#08796D","require approval":"#AF660D","deny":"#BE414C","invalid input":"#63559B"}


def table(records):
    st.dataframe(records, hide_index=True, use_container_width=True)


def download(label, records, name):
    st.download_button(label, export(records), name + ".csv", "text/csv")


if page == pages[0]:
    st.subheader("Routing overview")
    st.caption(f"{state.source}  ·  {len(rows)} requests in the active batch")
    for col, (key, color) in zip(st.columns(4), colors.items()):
        n = sum(r["decision"] == key for r in rows)
        col.markdown(f'<div class="card">{key.capitalize()}<strong style="color:{color}">{n}</strong><span>{n/len(rows):.1%} of requests</span></div>', unsafe_allow_html=True)
    st.subheader("Audit log")
    st.caption("Latest first · Includes the initial batch and all runs in this session.")
    choice = st.selectbox("Filter by decision", ["All decisions", *colors])
    log = [r for r in reversed(state.audit) if choice == "All decisions" or r["decision"] == choice]
    if log:
        table([{k:r[k] for k in ("case_id","decision","tool","reason","requested_action","role","intent","output","status")} for r in log])
        download("Export audit log", log, "audit")
    else:
        st.info("No matching requests.")
elif page == pages[1]:
    st.subheader("Simulate a request")
    left, right = st.columns(2, gap="large")
    with left:
        with st.form("simulate"):
            role = st.selectbox("Role", ROLES)
            action = st.selectbox("Requested action", [*PAIRS,""], format_func=lambda s:s or "(missing)")
            intent = st.selectbox("Intent", ["Infer from action for demo", *PAIRS.values()])
            if st.form_submit_button("Run simulation", type="primary"):
                if intent.startswith("Infer"):
                    intent = PAIRS.get(action, "unknown request")
                state.last = process(dict(case_id=f"SIM-{len(state.audit)+1:04}", role=role,
                                          requested_action=action, intent=intent))
                state.audit.append(state.last)
    with right:
        st.markdown("#### Decision trace")
        if "last" in state:
            r = state.last
            st.caption(f'Last run · {r["case_id"]} · {r["role"]} · {r["intent"]} · {r["requested_action"] or "missing action"}')
            {"allow read":st.success,"require approval":st.warning}.get(r["decision"],st.error)(r["decision"].upper())
            st.write("**1  ·  Policy check**", r["reason"])
            st.write("**2  ·  Tool**", r["tool"])
            st.write("**3  ·  Result**", r["output"])
        else:
            st.info("Run a request to see the policy decision and simulated output.")
elif page == pages[2]:
    st.subheader("Process a CSV")
    st.caption("Synthetic records only · UTF-8 · Up to 1 MB · Leave the upload empty to rerun the practice file.")
    st.code("case_id,intent,requested_action,role,expected_decision")
    raw = (DATA / "practice-data.csv").read_bytes()
    st.download_button("Download sample", raw, "practice-data.csv", "text/csv")
    file = st.file_uploader("Optional CSV · expected_decision may be omitted", type="csv")
    if st.button("Run batch", type="primary"):
        try:
            batch = list(map(process, parse(file.getvalue() if file else raw)))
        except (ValueError, csv.Error) as exc:
            st.error(f"Batch rejected. Previous results retained. {exc}")
        else:
            state.batch = rows = batch
            state.source = file.name if file else "practice-data.csv"
            state.audit.extend(rows)
            st.success(f"Processed {len(rows)} requests.")
    st.caption(f"Active batch · {state.source}")
    table(rows)
    download("Export results", rows, "routing")
else:
    st.subheader("Validation Center")
    st.caption("Fixed practice data and synthetic tests · Independent of uploaded batches.")
    if st.button("Rerun tests", type="primary"):
        _, state.tests, state.traces = check()
    tests = state.tests
    hits = sum(t["pass_fail"]=="PASS" for t in tests)
    st.progress(hits/len(tests), text=f"{hits} of {len(tests)} checks passed")
    table(tests)
    download("Export validation", tests, "validation")
    key = st.selectbox("Inspect test evidence", list(state.traces))
    st.json(state.traces[key])
    st.download_button("Export traces", json.dumps(state.traces,indent=2),"traces.json","application/json")
