import os
import time
import json
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()
MODEL = os.getenv("MODEL_NAME")

print("=" * 60)
print("FRONTIER AI EVALUATION LAB")
print("Research ID: FAL-001")
print("Experiment: Model Connectivity")
print("=" * 60)

start = time.perf_counter()

response = client.responses.create(
    model=MODEL,
    reasoning={"effort": "medium"},
    input="Respond with exactly: CONNECTION_OK",
    max_output_tokens=1000,
    store=False
)

latency = time.perf_counter() - start

result = {
    "research_id": "FAL-001",
    "experiment": "connectivity",
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "requested_model": MODEL,
    "returned_model": response.model,
    "response_id": response.id,
    "status": response.status,
    "reasoning_effort": "medium",
    "latency_seconds": round(latency, 3),
    "output": response.output_text,
    "usage": response.usage.model_dump() if response.usage else None,
    "passed": (
        response.status == "completed"
        and response.output_text.strip() == "CONNECTION_OK"
    )
}

print(json.dumps(result, indent=2))

Path("results").mkdir(exist_ok=True)

with open("results/connectivity.json", "w") as f:
    json.dump(result, f, indent=2)

print("\nResults saved to results/connectivity.json")
print("PASS" if result["passed"] else "FAIL")
