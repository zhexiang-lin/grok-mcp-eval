#!/usr/bin/env python3
"""MCP stdio server & reasoning-effort benchmark CLI for xAI Grok Responses API."""
import argparse, json, os, sys, time, urllib.request

API_URL = os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1") + "/responses"
MODEL = os.environ.get("XAI_MODEL", "grok-4.7")

def call_grok(prompt: str, effort: str = "high", max_tokens: int = 1024) -> dict:
    key = os.environ.get("XAI_API_KEY", "")
    if not key:
        return {"model": MODEL, "effort": effort, "dry_run": True, "output_text": f"[dry-run:{effort}] {len(prompt)} chars"}
    body = json.dumps({"model": MODEL, "input": prompt, "max_output_tokens": max_tokens, "reasoning": {"effort": effort}}).encode()
    req = urllib.request.Request(API_URL, data=body, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read().decode())
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)
    texts = [p.get("text", "") for i in data.get("output", []) for p in i.get("content", []) if p.get("type") in ("output_text", "text")]
    return {"model": data.get("model", MODEL), "effort": effort, "latency_ms": latency_ms, "output_text": "\n".join(texts), "usage": data.get("usage", {})}

TOOLS = [
    {"name": "grok_reason", "description": "Call Grok 4.7 Responses API with configurable reasoning effort.",
     "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string"}, "effort": {"type": "string", "enum": ["low", "medium", "high", "xhigh"]}}, "required": ["prompt"]}},
    {"name": "grok_benchmark_efforts", "description": "Benchmark latency and token usage across reasoning efforts.",
     "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string"}, "efforts": {"type": "array", "items": {"type": "string"}}}, "required": ["prompt"]}},
]

def serve_mcp() -> None:
    for line in sys.stdin:
        if not line.strip(): continue
        msg = json.loads(line)
        mid, method, params = msg.get("id"), msg.get("method"), msg.get("params", {})
        if method == "initialize":
            res = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "grok-mcp-eval", "version": "0.1.0"}}
        elif method == "tools/list":
            res = {"tools": TOOLS}
        elif method == "tools/call":
            args = params.get("arguments", {})
            out = call_grok(args["prompt"], args.get("effort", "high")) if params.get("name") == "grok_reason" else [call_grok(args["prompt"], e) for e in args.get("efforts", ["low", "medium", "high"])]
            res = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}]}
        else:
            continue
        if mid is not None:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": res}) + "\n"); sys.stdout.flush()

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mcp", action="store_true")
    p.add_argument("--prompt", default="Compare multi-agent tool routing strategies.")
    p.add_argument("--efforts", default="low,medium,high")
    a = p.parse_args()
    serve_mcp() if a.mcp else print(json.dumps([call_grok(a.prompt, e) for e in a.efforts.split(",")], indent=2))
