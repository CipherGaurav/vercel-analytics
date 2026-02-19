from http.server import BaseHTTPRequestHandler
import json
import statistics

DATA = [
  {"region": "apac", "service": "catalog", "latency_ms": 205.7, "uptime_pct": 97.357},
  {"region": "apac", "service": "payments", "latency_ms": 167.19, "uptime_pct": 98.034},
  {"region": "apac", "service": "catalog", "latency_ms": 165.01, "uptime_pct": 97.573},
  {"region": "apac", "service": "recommendations", "latency_ms": 226.46, "uptime_pct": 97.494},
  {"region": "apac", "service": "catalog", "latency_ms": 159.96, "uptime_pct": 97.825},
  {"region": "apac", "service": "checkout", "latency_ms": 223.13, "uptime_pct": 97.313},
  {"region": "apac", "service": "support", "latency_ms": 189.96, "uptime_pct": 98.792},
  {"region": "apac", "service": "payments", "latency_ms": 160.14, "uptime_pct": 99.278},
  {"region": "apac", "service": "recommendations", "latency_ms": 188.48, "uptime_pct": 99.31},
  {"region": "apac", "service": "recommendations", "latency_ms": 171.24, "uptime_pct": 97.624},
  {"region": "apac", "service": "payments", "latency_ms": 167.48, "uptime_pct": 98.936},
  {"region": "apac", "service": "catalog", "latency_ms": 174.24, "uptime_pct": 97.722},
  {"region": "emea", "service": "checkout", "latency_ms": 168.92, "uptime_pct": 98.232},
  {"region": "emea", "service": "checkout", "latency_ms": 151.36, "uptime_pct": 98.965},
  {"region": "emea", "service": "support", "latency_ms": 139.9, "uptime_pct": 99.148},
  {"region": "emea", "service": "support", "latency_ms": 200.86, "uptime_pct": 98.762},
  {"region": "emea", "service": "recommendations", "latency_ms": 199.02, "uptime_pct": 98.569},
  {"region": "emea", "service": "catalog", "latency_ms": 109.81, "uptime_pct": 97.197},
  {"region": "emea", "service": "payments", "latency_ms": 192.61, "uptime_pct": 99.085},
  {"region": "emea", "service": "checkout", "latency_ms": 141.67, "uptime_pct": 97.822},
  {"region": "emea", "service": "checkout", "latency_ms": 187.64, "uptime_pct": 98.192},
  {"region": "emea", "service": "checkout", "latency_ms": 115.17, "uptime_pct": 98.205},
  {"region": "emea", "service": "support", "latency_ms": 150.68, "uptime_pct": 97.204},
  {"region": "emea", "service": "payments", "latency_ms": 110.8, "uptime_pct": 98.998},
  {"region": "amer", "service": "checkout", "latency_ms": 190.98, "uptime_pct": 98.566},
  {"region": "amer", "service": "catalog", "latency_ms": 216.41, "uptime_pct": 98.813},
  {"region": "amer", "service": "catalog", "latency_ms": 164.55, "uptime_pct": 98.193},
  {"region": "amer", "service": "payments", "latency_ms": 146.44, "uptime_pct": 98.135},
  {"region": "amer", "service": "catalog", "latency_ms": 212.38, "uptime_pct": 97.489},
  {"region": "amer", "service": "payments", "latency_ms": 125.59, "uptime_pct": 98.269},
  {"region": "amer", "service": "payments", "latency_ms": 173.98, "uptime_pct": 97.165},
  {"region": "amer", "service": "support", "latency_ms": 175.4, "uptime_pct": 98.559},
  {"region": "amer", "service": "recommendations", "latency_ms": 184.29, "uptime_pct": 98.968},
  {"region": "amer", "service": "checkout", "latency_ms": 167.65, "uptime_pct": 97.328},
  {"region": "amer", "service": "recommendations", "latency_ms": 168.67, "uptime_pct": 97.833},
  {"region": "amer", "service": "catalog", "latency_ms": 135.16, "uptime_pct": 97.121},
]

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Content-Type": "application/json",
}

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        for k, v in CORS_HEADERS.items():
            self.send_header(k, v)
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        regions = body.get("regions", [])
        threshold = body.get("threshold_ms", 200)

        result = {}
        for region in regions:
            records = [d for d in DATA if d["region"] == region]
            if not records:
                continue
            latencies = sorted([d["latency_ms"] for d in records])
            uptimes = [d["uptime_pct"] for d in records]
            n = len(latencies)
            p95_idx = min(int(n * 0.95), n - 1)
            result[region] = {
                "avg_latency": round(statistics.mean(latencies), 4),
                "p95_latency": round(latencies[p95_idx], 4),
                "avg_uptime": round(statistics.mean(uptimes), 4),
                "breaches": len([l for l in latencies if l > threshold]),
            }

        self.send_response(200)
        for k, v in CORS_HEADERS.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())
