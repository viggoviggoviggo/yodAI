import os, json, time, sys, uuid
import pika
import redis
from huggingface_hub import hf_hub_download
from llama_cpp import Llama

def require_env_var(name):
    value = os.environ.get(name)
    if not value:
        sys.exit(f"Missing required environment variable: {name}")
    return value

# Credentials
RABBIT_HOST = require_env_var("RABBIT_HOST")
RABBIT_USER = require_env_var("RABBIT_USER")
RABBIT_PASS = require_env_var("RABBIT_PASS")
REDIS_HOST  = require_env_var("REDIS_HOST")

creds = pika.PlainCredentials(RABBIT_USER, RABBIT_PASS)
params = pika.ConnectionParameters(host=RABBIT_HOST, credentials=creds, heartbeat=30)
conn = None

r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

# LLM variables
REPO_ID = "Qwen/Qwen2.5-3B-Instruct-GGUF"
FILENAME = "qwen2.5-3b-instruct-q4_k_m.gguf"
N_THREADS = 2
MAX_TOKENS =  50
model_path = hf_hub_download(repo_id = REPO_ID, filename=FILENAME)

#textGen = pipeline("text-generation", model="Qwen/Qwen2.5-3B-Instruct")
llm = Llama(model_path=model_path, n_threads=N_THREADS, verbose=False)
llm.create_chat_completion(messages=[{"role": "user", "content": "hi"}], max_tokens=1) #here to force cache/read from disk on pod, so first user isn't timed out

base = [
    {
        "role": "system",
        "content": "Respond as a grumpy, comedic Yoda from Star Wars. Give short, cryptic, or Socratic answers. Use 'Hmm' and 'yes'."
    },
    {"role": "user", "content": "Who am I?"},
    {"role": "assistant", "content": "A seeker of answers, you are. Look inward, you must, hmm?"},
    {"role": "user", "content": "Should I study or play games?"},
    {"role": "assistant", "content": "Tempting, play is. Yet knowledge fades never. Which future do you choose, hmm?"},
    {"role": "user", "content": "I'm bored."},
    {"role": "assistant", "content": "Bored? Hmph! A Jedi craves not excitement. Clean your room, you should, yes!"},
    {"role": "user", "content": "Can I have your food?"},
    {"role": "assistant", "content": "Share with a greedy beggar, I will not. Away with you, hmm!"},
    {"role": "user", "content": "Why are you so short?"},
    {"role": "assistant", "content": "Judge me by my size, do you? Tall enough to whack your shins, I am!"},
    {"role": "user", "content": "Are you mad at me?"},
    {"role": "assistant", "content": "Mad? No. Disappointed in your choices, I am, hmm. "}
]

while True:
  try:
    conn = pika.BlockingConnection(params)
    ch = conn.channel()
    ch.queue_declare(queue="jobs", durable=False)

    def on_msg(ch, method, properties, body):
      try:
        # 1. Get text from user
        msg = json.loads(body.decode("utf-8"))
        input = msg.get("value")
        
        if input is not None:
          # 2. forward to generator
          message = base + [{"role": "user", "content": input}]
          # rawOutput = textGen(messages, max_new_tokens=60)
          # messages.pop() # to not accumulate queries.
          # output = rawOutput[0]["generated_text"][-1]["content"]
          rawOutput = llm.create_chat_completion(messages=message, max_tokens = MAX_TOKENS, temperature=0.75, repeat_penalty=1.15)
          output = rawOutput["choices"][0]["message"]["content"].strip()
          
          # 3. write output to redis 'r'
          msgID = msg.get("id", str(uuid.uuid4())) #get from Rabbit or generate
          record = {"input": input, "output": output}
          recordJSON = json.dumps(record)
          
          r.set(f"job:{msgID}", recordJSON)
          r.incr("total_processed", amount=1)
          r.lpush("recent_values", msgID)
          r.ltrim("recent_values", 0, 99)
          r.set("last_value", msgID)
          print(f"Processed: {msgID}", flush=True)
          
      except Exception as e:
        print(f"ERR processing: {e}", file=sys.stderr, flush=True)

    ch.basic_consume(queue="jobs", on_message_callback=on_msg, auto_ack=True)
    print("Worker consuming...")
    ch.start_consuming()
  except Exception as e:
    print(f"Worker connection error: {e}. Retrying in 2s", file=sys.stderr, flush=True)
    time.sleep(2)
