# grok-mcp-eval

Zero-dependency Model Context Protocol (MCP) stdio server and reasoning-effort benchmark CLI for the xAI Grok Responses API (`grok-4.7` / `https://api.x.ai/v1/responses`), built for Grok Build and multi-agent evaluation workflows.

## Features
- **MCP Stdio Server (`--mcp`)**: Exposes `grok_reason` and `grok_benchmark_efforts` tools over JSON-RPC 2.0 for Grok Build and MCP-compatible agents.
- **Reasoning Effort Benchmarks**: Compares latency, token usage, and prompt-cache hits across `low`, `medium`, `high`, and `xhigh` reasoning efforts.

## Quickstart
```bash
export XAI_API_KEY="your_api_key"
python3 grok_mcp_eval.py --prompt "Compare multi-agent tool routing strategies" --efforts low,medium,high
python3 grok_mcp_eval.py --mcp
```

## License
MIT
