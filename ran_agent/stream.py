"""python -m ran_agent.stream produce | consume  (alarms -> Kafka -> agent -> PostgreSQL)"""
import json, os, sys
from kafka import KafkaProducer, KafkaConsumer
import psycopg
from .data import table
from .graph import run
BROKER = os.getenv("KAFKA", "localhost:9092")
def produce():
    p = KafkaProducer(bootstrap_servers=BROKER, value_serializer=lambda v: json.dumps(v).encode())
    for a in table("alarms.csv"):
        if a["severity"] == "major": p.send("alarms", a)
    p.flush()
def consume():
    c = KafkaConsumer("alarms", bootstrap_servers=BROKER, group_id="triage", auto_offset_reset="earliest",
                      enable_auto_commit=False, value_deserializer=json.loads)
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
        db.execute("create table if not exists tickets(cell text, at text, body jsonb, primary key(cell, at))")
        for m in c:
            a = m.value
            t = run(a["cell"], a["ts"])["ticket"]
            db.execute("insert into tickets values(%s,%s,%s) on conflict do nothing", (a["cell"], a["ts"], json.dumps(t)))
            c.commit()
if __name__ == "__main__": {"produce": produce, "consume": consume}[sys.argv[1]]()
