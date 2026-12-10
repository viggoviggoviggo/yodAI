import os, json, time, uuid
from flask import Flask, request, jsonify
import pika
import redis

def require_env_var(name):
    value = os.environ.get(name)
    if not value:
        sys.exit(f"Missing required environment variable: {name}")
    return value

RABBIT_HOST = require_env_var("RABBIT_HOST")
RABBIT_USER = require_env_var("RABBIT_USER")
RABBIT_PASS = require_env_var("RABBIT_PASS")
REDIS_HOST  = require_env_var("REDIS_HOST")

app = Flask(__name__, static_folder="../frontend", static_url_path="")

# app = Flask(__name__)

def get_rabbit_connection():
  creds = pika.PlainCredentials(RABBIT_USER, RABBIT_PASS)
  params = pika.ConnectionParameters(
    host=RABBIT_HOST,
    credentials=creds,
    heartbeat=30
  )
  return pika.BlockingConnection(params)

def get_redis():
  return redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

@app.route("/api/submit", methods=["POST"])
def submit():
  payload = request.get_json(force=True, silent=True) or {}
  message = payload.get("message")
  if message is None:
    return jsonify({"Error": "missing 'message'"}), 400

  jobID = str(uuid.uuid4()) #to be able to retrieve messages async
  # Publish to RabbitMQ
  conn = get_rabbit_connection()
  ch = conn.channel()
  ch.queue_declare(queue="jobs", durable=False)
  ch.basic_publish(exchange="", routing_key="jobs", 
                   #body=message.encode("utf-8"))
                   body=json.dumps({"id": jobID, "value": message}).encode("utf-8"))
  conn.close()

  return jsonify({"status": "queued", "id": jobID})

@app.route("/api/prophecy/<jobID>", methods=["GET"])
def reply(jobID):
  r = get_redis()
  reply = r.get(f"job:{jobID}")
  if reply is None:
    return jsonify({"status": "not available"}), 202
  return jsonify({"status": "done", "input": json.loads(reply)["input"],"reply": json.loads(reply)["output"]})

@app.route("/api/prophecy/<jobID>", methods=["DELETE"])
def delete(jobID):
  r = get_redis()
  something = r.getdel(f"job:{jobID}")
  if something is None:
    return jsonify({"error": "ID not found"}), 404
     
  return jsonify({"status": "done"})

@app.route("/api/stats", methods=["GET"])
def stats():
  r = get_redis()
  total = int(r.get("total_processed") or 0)
  last = r.get("last_value")
  lastinput = json.loads(r.get(f"job:{last}"))["input"]
  lastoutput = json.loads(r.get(f"job:{last}"))["output"]
  recent = r.lrange("recent_values", 0, 9)  # latest 10
  return jsonify({"total_processed": total, "last_ID": last, "last_input": lastinput, "last_output": lastoutput, "recent_IDs": recent})

# @app.route("/", methods=["GET"])
# def root():
#   return jsonify({"ok": True, "msg": "NGINX -> App -> MQ -> Worker -> Redis demo will be rolled back"})

@app.route("/", methods=["GET"])
def root():
  return app.send_static_file("index.html")

if __name__ == "__main__":
  # Run the Flask app without the reloader (avoids fsnotify/inotify issues)
  print("Starting Flask on 0.0.0.0:5000", flush=True)
  app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
