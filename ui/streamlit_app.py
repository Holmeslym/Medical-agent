from __future__ import annotations

import requests
import streamlit as st


st.set_page_config(page_title="CDF-Agent Stage A", layout="wide")

st.title("CDF-Agent｜Stage A（MVP 0.1）最小闭环")
st.caption("演示用途：AI 辅助随访，不诊断不处方；高风险需人工审核。")

api_base = st.sidebar.text_input("API Base", value="http://127.0.0.1:8000")
patient_id = st.sidebar.text_input("patient_id（脱敏/模拟）", value="demo-patient-001")

if "session_id" not in st.session_state:
    st.session_state["session_id"] = ""

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1) Session")
    if st.button("Create session"):
        r = requests.post(f"{api_base}/api/v1/sessions", json={"patient_id": patient_id}, timeout=10)
        r.raise_for_status()
        st.session_state["session_id"] = r.json()["session_id"]
    st.write("session_id:", st.session_state["session_id"] or "(empty)")

    st.subheader("2) Message")
    msg = st.text_area("message", value="我今天血压 190/120，头有点晕。", height=120)
    if st.button("Send message", disabled=not st.session_state["session_id"]):
        r = requests.post(
            f"{api_base}/api/v1/sessions/{st.session_state['session_id']}/message",
            json={"message": msg},
            timeout=20,
        )
        r.raise_for_status()
        st.session_state["last_resp"] = r.json()

with col2:
    st.subheader("Response")
    resp = st.session_state.get("last_resp")
    if resp:
        st.json(
            {
                "request_id": resp.get("request_id"),
                "session_id": resp.get("session_id"),
                "state_version": resp.get("state_version"),
                "updated_at": resp.get("updated_at"),
                "next_action": resp.get("next_action"),
            }
        )
        st.markdown("### assistant_message")
        st.write(resp.get("assistant_message", ""))
        with st.expander("citations"):
            st.json(resp.get("citations", []))

        if resp.get("next_action") == "HUMAN_REVIEW":
            st.markdown("### Human Review（HITL）")
            action = st.selectbox("action", ["approve", "reject", "reject_replan", "escalate"])
            comment = st.text_input("comment", value="OK")
            if st.button("Submit human_review"):
                r = requests.post(
                    f"{api_base}/api/v1/sessions/{st.session_state['session_id']}/human_review",
                    json={"action": action, "actor_role": "doctor", "comment": comment},
                    timeout=20,
                )
                r.raise_for_status()
                st.session_state["last_resp"] = r.json()
    else:
        st.info("先创建 session 并发送 message。")

