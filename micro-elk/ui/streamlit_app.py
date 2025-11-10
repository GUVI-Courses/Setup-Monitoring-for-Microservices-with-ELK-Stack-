import streamlit as st
import requests
import time
import pandas as pd

ORDER_URL = "http://order:5000/order"   # reachable inside Docker network
ORDER_HEALTH = "http://order:5000/health"
PAY_HEALTH = "http://payment:5000/health"

st.set_page_config(page_title="Microservices Demo", layout="wide")
st.title(" Microservices + ELK Demo")
st.write("Order Service → Payment Service → (logs) → Filebeat → Logstash → Elasticsearch → Kibana")

# --- Health checks ---
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("Check Order Service Health"):
        try:
            r = requests.get(ORDER_HEALTH, timeout=2).json()
            st.success(f"Order Health: {r}")
        except Exception as e:
            st.error(f"Order Health Error: {e}")
with col2:
    if st.button("Check Payment Service Health"):
        try:
            r = requests.get(PAY_HEALTH, timeout=2).json()
            st.success(f"Payment Health: {r}")
        except Exception as e:
            st.error(f"Payment Health Error: {e}")
with col3:
    st.info("Open Kibana at http://localhost:5601 (after stack is up)")

st.markdown("---")

# --- Order creation controls ---
st.subheader("Create Orders")
order_prefix = st.text_input("Order ID prefix", value="o")
num_orders = st.slider("How many orders to create?", 1, 50, 10)
simulate_delay = st.checkbox("Add small delay between calls (100ms)", value=True)

if "results" not in st.session_state:
    st.session_state.results = []

def create_order(order_id):
    try:
        res = requests.post(
            ORDER_URL,
            json={"order_id": order_id},
            timeout=3
        )
        ok = res.status_code == 200
        data = res.json()
        pay_status = data.get("payment", {}).get("payment_status") if ok else "N/A"
        return {
            "order_id": order_id,
            "http_code": res.status_code,
            "payment_status": pay_status if pay_status else "N/A",
            "raw": data
        }
    except Exception as e:
        return {
            "order_id": order_id,
            "http_code": 0,
            "payment_status": "ERROR",
            "raw": {"error": str(e)}
        }

if st.button(" Send Orders"):
    new_rows = []
    for i in range(num_orders):
        oid = f"{order_prefix}-{int(time.time())}-{i}"
        new_rows.append(create_order(oid))
        if simulate_delay:
            time.sleep(0.1)
    st.session_state.results.extend(new_rows)

# --- Results table & quick stats ---
if st.session_state.results:
    df = pd.DataFrame(st.session_state.results)
    left, right = st.columns([2,1])
    with left:
        st.caption("Latest results")
        st.dataframe(df[["order_id", "http_code", "payment_status"]].iloc[::-1], use_container_width=True, height=360)
    with right:
        success = (df["payment_status"] == "SUCCESS").sum()
        failed  = (df["payment_status"] == "FAILED").sum()
        st.metric(" Payments SUCCESS", success)
        st.metric(" Payments FAILED", failed)
        st.write("Tip: Open Kibana → Discover → index: `micro-logs-*` to see these logs in real-time.")
