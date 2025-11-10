from flask import Flask, request, jsonify
import logging, json, sys, time, requests, os

app = Flask(__name__)
logging.basicConfig(stream=sys.stdout, level=logging.INFO, format='%(message)s')

PAYMENT_URL = os.getenv("PAYMENT_URL", "http://payment:5000/pay")

@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200

@app.route("/order", methods=["POST"])
def create_order():
    body = request.get_json(force=True, silent=True) or {}
    order_id = body.get("order_id", f"o-{int(time.time())}")
    trace_id = str(time.time())

    log = {
        "@timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "service": "order",
        "level": "INFO",
        "message": "Order created",
        "order_id": order_id,
        "trace_id": trace_id,
        "path": "/order"
    }
    logging.info(json.dumps(log))

    try:
        res = requests.post(PAYMENT_URL, json={"order_id": order_id, "trace_id": trace_id}, timeout=3)
        return jsonify({"order_id": order_id, "payment": res.json()})
    except Exception as e:
        err_log = {
            "@timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "service": "order",
            "level": "ERROR",
            "message": f"Payment call failed: {e}",
            "order_id": order_id,
            "trace_id": trace_id
        }
        logging.info(json.dumps(err_log))
        return jsonify({"error": "payment_failed", "detail": str(e)}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
