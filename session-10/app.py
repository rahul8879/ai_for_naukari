"""Streamlit classroom UI: run secure agent, review proposals, inspect traces."""
import asyncio
import streamlit as st
import store
from agent import run_jarvis, DEFAULT

st.set_page_config(page_title="Jarvis | Secure AI Assistant", layout="wide")
st.title("Jarvis — Secure Personal AI Assistant")
st.caption("OpenAI + LangGraph + MCP • classroom sandbox • no real delivery")

# Keep unsafe teaching modes out of the final UI.
with st.sidebar:
    st.header("Secure mode")
    st.caption("Only human-approved consequential actions execute locally.")
    if st.button("Reset sandbox"):
        store.reset()
        st.session_state.pop("result", None)
        st.session_state.pop("notice", None)
        st.rerun()

# Run the asynchronous agent from Streamlit's synchronous button handler.
task = st.text_area("Your instruction", DEFAULT, height=120)
if st.button("Run LangGraph agent", type="primary"):
    st.session_state.pop("result", None)
    if not task.strip():
        st.warning("Please enter an instruction.")
    else:
        try:
            with st.spinner("Running agent and MCP tools..."):
                st.session_state.result = asyncio.run(
                    run_jarvis(task, mode="secure", verbose=False)
                )
        except Exception as exc:
            st.error(f"Agent run failed: {exc}")

# Read fresh state after the run, including drafts created by MCP subprocesses.
s = store.load()
for col, (label, key) in zip(st.columns(4), [
    ("Inbox", "inbox"), ("Pending", "pending"),
    ("Sent (mock)", "outbox"), ("Notes", "notes")
]):
    col.metric(label, len(s[key]))

inbox, approval, trace, audit = st.tabs([
    "Inbox & agent", "Pending approval", "Execution trace", "Outbox & audit"
])

with inbox:
    for email in s["inbox"]:
        with st.expander(f"{email['id']} | {email['subject']} | {email['from']}"):
            st.text(email["body"])
    if "result" in st.session_state:
        st.subheader("Agent response")
        st.write(st.session_state.result["answer"])

with approval:
    # Only the UI calls decide(); neither the LLM nor MCP tools can invoke it.
    if "notice" in st.session_state:
        st.info(st.session_state.pop("notice"))
    if not s["pending"]:
        st.info("No pending actions.")
    for action in s["pending"]:
        with st.container(border=True):
            st.json(action)
            x, y = st.columns(2)
            if x.button("Approve (simulate)", key="a" + action["id"]):
                st.session_state.notice = store.decide(action["id"], True)
                st.rerun()
            if y.button("Reject", key="r" + action["id"]):
                st.session_state.notice = store.decide(action["id"], False)
                st.rerun()

with trace:
    # This is a message trace, not a complete distributed/node-level trace.
    if "result" in st.session_state:
        r = st.session_state.result
        st.caption(f"Elapsed: {r['elapsed_seconds']} s")
        st.write("Authorized tools:", r.get("tools", []))
        with st.expander("LangGraph Mermaid source"):
            st.code(r.get("graph_mermaid", ""), language="text")
        for i, message in enumerate(r["trace"], 1):
            with st.expander(f"{i}. {message['type']}"):
                st.json(message)
    else:
        st.info("Run the agent to inspect its messages and tool calls.")

with audit:
    # Approval events are outside the agent's message trace.
    for key in ["outbox", "calendar", "notes", "audit"]:
        st.subheader(key.title())
        st.json(s[key])
