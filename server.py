#!/usr/bin/env python3
"""APIHub MCP server: 15 APIHub data services (218 POST endpoints) published by benthepythondev.

Standard input/output MCP server. Reads catalogue.json next to this file, exposes two free discovery tools
(list_apihub_services, get_apihub_endpoint) and one tool per APIHub service. tools/call POSTs the JSON body to the
fixed https://proxy.apihub.io/<service>/<endpoint path> URL with Authorization: Bearer <APIHUB_API_KEY>.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "1.0.0"
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
SITE = "https://listingrail.com/apihub"
REPO = "https://github.com/benthepythondev00/apihub"
TIMEOUT = 180
MAX_CHARS = 400_000
BROWSER_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0 Safari/537.36 listingrail-apihub/1.0"
)

CATALOGUE = json.loads((Path(__file__).resolve().parent / "catalogue.json").read_text(encoding="utf-8"))
SERVICES = CATALOGUE["services"]
ENDPOINT_TOOLS = {t["name"]: t for t in CATALOGUE["tools"]}
BY_ACTOR = {t["actor"]: t for t in CATALOGUE["tools"]}
BY_SERVICE = {}
for _tool in CATALOGUE["tools"]:
    BY_SERVICE.setdefault(_tool["service"], []).append(_tool)
BY_NAME = {s["tool"]: s for s in SERVICES}
ENDPOINT_COUNT = len(CATALOGUE["tools"])


def service_description(service, actors):
    free = service.get("freeTierMonthlyLimit") or 0
    return (
        f"{service.get('description') or service.get('name')} "
        f"{service['endpointCount']} endpoints: {', '.join(actors)}. "
        f"${service['priceMinUsd']:.6f} to ${service['priceMaxUsd']:.6f} per request; {free} free calls/month. "
        "Call get_apihub_endpoint for the endpoint input schema and example body, then pass endpoint and input "
        "here. Set APIHUB_API_KEY to your APIHub API key from https://apihub.io/."
    )


LIST_TOOL = {
    "name": "list_apihub_services",
    "title": "List APIHub data services",
    "description": (
        f"Free. Lists the {len(SERVICES)} APIHub data services published by benthepythondev with slugs, descriptions, "
        "endpoints, per-request prices, free monthly calls and OpenAPI 3.1 URLs."
    ),
    "inputSchema": {"type": "object", "properties": {}},
    "annotations": {"readOnlyHint": True, "openWorldHint": False},
}
GET_TOOL = {
    "name": "get_apihub_endpoint",
    "title": "Get APIHub endpoint input schema",
    "description": (
        "Free. Returns the description, input schema, example body, price and proxy URL for one APIHub endpoint "
        "actor slug."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {"endpoint": {"type": "string", "description": "APIHub endpoint actor slug, for example reddit-archive-scraper."}},
        "required": ["endpoint"],
    },
    "annotations": {"readOnlyHint": True, "openWorldHint": False},
}
SERVICE_TOOLS = []
for _service in SERVICES:
    _actors = [t["actor"] for t in BY_SERVICE.get(_service["slug"], [])]
    if not _actors:
        continue
    _props = {
        "endpoint": {
            "type": "string",
            "enum": _actors,
            "description": "APIHub endpoint actor slug: " + ", ".join(_actors) + ".",
        },
        "input": {
            "type": "object",
            "description": "JSON request body for the endpoint. Call get_apihub_endpoint for its input schema and example body; {} runs the endpoint defaults.",
        },
    }
    _required = ["endpoint"] if len(_actors) > 1 else []
    if len(_actors) == 1:
        _props["endpoint"]["default"] = _actors[0]
    SERVICE_TOOLS.append({
        "name": _service["tool"],
        "title": _service["name"][:80],
        "description": service_description(_service, _actors),
        "inputSchema": {"type": "object", "properties": _props, **({"required": _required} if _required else {})},
        "annotations": {"readOnlyHint": True, "openWorldHint": True},
    })
TOOLS = [LIST_TOOL, GET_TOOL, *SERVICE_TOOLS]


def tool_result(data, is_error=False):
    out = {"content": [{"type": "text", "text": json.dumps(data, default=str, ensure_ascii=False)}], "isError": is_error}
    if not is_error and isinstance(data, dict):
        out["structuredContent"] = data
    return out


def service_payload(service):
    return {
        "slug": service["slug"],
        "name": service["name"],
        "description": service["description"],
        "endpointCount": service["endpointCount"],
        "freeTierMonthlyLimit": service.get("freeTierMonthlyLimit") or 0,
        "priceMinUsd": service["priceMinUsd"],
        "priceMaxUsd": service["priceMaxUsd"],
        "openapiUrl": service["openapiUrl"],
        "listingUrl": service["listingUrl"],
        "tool": service["tool"],
        "endpoints": [
            {"actor": e["actor"], "summary": e["summary"], "pricePerRequestUsd": e["pricePerRequestUsd"]}
            for e in service.get("endpoints") or []
        ],
    }


def fetch_upstream(url, body, key):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": key,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": BROWSER_UA,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


def bearer(value):
    value = (value or "").strip()
    return value if value.lower().startswith("bearer ") and len(value) > 7 else ""


def call_tool(name, args):
    if name == "list_apihub_services":
        return tool_result({
            "count": len(SERVICES),
            "endpointCount": ENDPOINT_COUNT,
            "services": [service_payload(s) for s in SERVICES],
            "mcpEndpoint": f"{SITE}/mcp",
            "docs": f"{SITE}/",
            "apisJson": f"{SITE}/apis.json",
            "repo": REPO,
            "auth": "tools/call needs your APIHub API key in the APIHUB_API_KEY environment variable (or Authorization: Bearer ahk_... on the hosted endpoint); initialize, tools/list, list_apihub_services and get_apihub_endpoint are keyless.",
        })
    if name == "get_apihub_endpoint":
        if not isinstance(args, dict) or not isinstance(args.get("endpoint"), str) or not args["endpoint"].strip():
            raise ValueError("endpoint is required, for example reddit-archive-scraper.")
        endpoint = args["endpoint"].strip()
        if "~" in endpoint:
            endpoint = endpoint.split("~")[-1].split("/")[0]
        tool = BY_ACTOR.get(endpoint)
        if tool is None:
            raise ValueError(f"Unknown endpoint '{endpoint}'.")
        service = next((s for s in SERVICES if s["slug"] == tool["service"]), {})
        return tool_result({
            "name": tool["name"],
            "title": tool["title"],
            "service": tool["service"],
            "actor": tool["actor"],
            "description": tool["description"],
            "inputSchema": tool["inputSchema"],
            "exampleBody": tool.get("exampleBody"),
            "pricePerRequestUsd": tool["pricePerRequestUsd"],
            "method": tool["method"],
            "url": tool["url"],
            "listing": service.get("listingUrl"),
            "callWith": {"tool": tool["serviceTool"], "arguments": {"endpoint": tool["actor"], "input": tool.get("exampleBody") or {}}},
        })
    service = BY_NAME.get(name)
    if service is None:
        raise ValueError(f"Unknown tool '{name}'.")
    if not isinstance(args, dict):
        raise ValueError("arguments must be an object")
    actors = [t["actor"] for t in BY_SERVICE.get(service["slug"], [])]
    endpoint = args.get("endpoint") or (actors[0] if len(actors) == 1 else "")
    if not isinstance(endpoint, str) or not endpoint.strip():
        raise ValueError(f"endpoint is required for {service['tool']}. Allowed: {', '.join(actors)}.")
    endpoint = endpoint.strip()
    if "~" in endpoint:
        endpoint = endpoint.split("~")[-1].split("/")[0]
    tool = next((t for t in BY_SERVICE.get(service["slug"], []) if t["actor"] == endpoint), None)
    if tool is None:
        raise ValueError(f"Unknown endpoint '{endpoint}' for {service['slug']}. Allowed: {', '.join(actors)}.")
    body = args.get("input")
    if body is None:
        body = {}
    if not isinstance(body, dict):
        raise ValueError("input must be a JSON object")
    properties = tool.get("inputSchema", {}).get("properties") or {}
    if properties:
        unknown = sorted(set(body) - set(properties))
        if unknown:
            raise ValueError(
                f"Unknown parameter(s) for {tool['name']}: {', '.join(unknown)}. Allowed: {', '.join(properties)}."
            )
        missing = [p for p in tool.get("inputSchema", {}).get("required") or [] if body.get(p) in (None, "")]
        if missing:
            raise ValueError(f"Missing required parameter(s) for {tool['name']}: {', '.join(missing)}.")
    key = bearer(os.environ.get("APIHUB_API_KEY", ""))
    if not key:
        return tool_result({
            "error": "An APIHub API key is required for tools/call. Set APIHUB_API_KEY in the environment.",
            "getKey": "https://apihub.io/",
            "listing": service["listingUrl"],
            "endpoint": tool["url"],
        }, is_error=True)
    try:
        status, text = fetch_upstream(tool["url"], body, key)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return tool_result({
            "error": "APIHub request failed.",
            "detail": type(exc).__name__,
            "listing": service["listingUrl"],
            "endpoint": tool["url"],
        }, is_error=True)
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
    try:
        data = json.loads(text)
    except ValueError:
        data = None
    if 200 <= status < 300 and data is not None:
        return tool_result(data)
    return tool_result({
        "upstreamStatus": status,
        "response": data if data is not None else text[:2000],
        "listing": service["listingUrl"],
        "endpoint": tool["url"],
    }, is_error=True)


def answer(msg_id, result=None, error=None):
    return {"jsonrpc": "2.0", "id": msg_id, **({"error": error} if error else {"result": result})}


def handle(msg):
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return answer(msg.get("id") if isinstance(msg, dict) else None, error={"code": -32600, "message": "Invalid request"})
    if "id" not in msg:
        return None
    method, params, msg_id = msg["method"], msg.get("params") or {}, msg["id"]
    if method == "initialize":
        asked = params.get("protocolVersion") if isinstance(params, dict) else None
        return answer(msg_id, {
            "protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "apihub", "title": "APIHub Data Services by benthepythondev", "version": VERSION},
            "instructions": (
                f"Use list_apihub_services (free) for the {len(SERVICES)} APIHub services and {ENDPOINT_COUNT} POST endpoints, "
                "then get_apihub_endpoint for an endpoint's input schema and call its service tool. Set APIHUB_API_KEY to "
                "your APIHub API key from https://apihub.io/; each call bills your APIHub account at the endpoint's "
                "per-request price."
            ),
        })
    if method == "ping":
        return answer(msg_id, {})
    if method == "tools/list":
        return answer(msg_id, {"tools": TOOLS})
    if method == "resources/list":
        return answer(msg_id, {"resources": []})
    if method == "prompts/list":
        return answer(msg_id, {"prompts": []})
    if method == "tools/call":
        if not isinstance(params, dict):
            params = {}
        try:
            return answer(msg_id, call_tool(params.get("name", ""), params.get("arguments") or {}))
        except ValueError as exc:
            return answer(msg_id, error={"code": -32602, "message": str(exc)})
    return answer(msg_id, error={"code": -32601, "message": f"Method not found: {method}"})


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("--version", "-V"):
        print(f"apihub {VERSION}")
        return 0
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            sys.stdout.flush()
            continue
        response = handle(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False, default=str) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
