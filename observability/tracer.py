import json
import time
from typing import Dict, Any
from datetime import datetime

class Tracer:
    def __init__(self, log_file: str = "trace.jsonl"):
        self.log_file = log_file
        self.events = []

    def log_event(self, event: Dict[str, Any]):
        event["timestamp"] = datetime.now().isoformat()
        self.events.append(event)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")

    def get_trace(self, trace_id: str) -> list:
        traces = []
        with open(self.log_file, "r", encoding="utf-8") as f:
            for line in f:
                event = json.loads(line)
                if event.get("trace_id") == trace_id:
                    traces.append(event)
        return traces

tracer = Tracer()