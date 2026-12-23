from streamlit.testing.v1 import AppTest
a=AppTest.from_file("app.py",default_timeout=12).run()
assert not a.exception and len(a.dataframe[0].value)==24
a.radio[0].set_value("Agent Simulator").run()
for act,d in zip(["read ticket","change plan","delete account",""],["allow read","require approval","deny","invalid input"]):
    a.selectbox[1].set_value(act)
    a.button[0].click().run()
    assert a.session_state.last["decision"]==d
a.radio[0].set_value("Batch Processing").run()
a.button[0].click().run()
assert len(a.dataframe[0].value)==24
a.radio[0].set_value("Validation Center").run()
a.button[0].click().run()
assert len(a.dataframe[0].value)==9
a.radio[0].set_value("Dashboard").run()
assert len(a.dataframe[0].value)==52
print("UI tests passed")
