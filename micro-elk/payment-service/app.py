from flask import Flask, request, jsonify
import logging, json, sys, random, time, os

app = Flask(__name__)
logging.basicConfig(stream=sys.stdout, level=logging.INFO, format='%(message)s')

FAIL_RATE = float(os.getenv("FAIL_RATE", "0.5"))

@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200

@app.route("/pay", methods=["POST"])
def pay():
    data = request.get_json(force=True, silent=True) or {}
    trace_id = data.get("trace_id", str(time.time()))
    order_id = data.get("order_id", "unknown")

    start = time.time()
    time.sleep(random.uniform(0.05, 0.3))
    success = random.random() > FAIL_RATE
    status = "SUCCESS" if success else "FAILED"
    latency_ms = int((time.time() - start) * 1000)

    log = {
        "@timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "service": "payment",
        "level": "ERROR" if not success else "INFO",
        "message": f"Payment {status}",
        "order_id": order_id,
        "trace_id": trace_id,
        "latency_ms": latency_ms,
        "path": "/pay"
    }
    logging.info(json.dumps(log))
    return jsonify({"payment_status": status, "latency_ms": latency_ms})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
