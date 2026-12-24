# APIHub MCP Server: install and connect

The APIHub MCP server wraps 16 APIHub data services (398 POST endpoints) published by benthepythondev.

- MCP manifest: `https://listingrail.com/apihub/.well-known/mcp.json` (also `.well-known/mcp.json` in the repository): 18 tools with argument schemas, 8 example prompts and a real keyless free sample call.
- Official MCP Registry: `io.github.benthepythondev00/apihub` v1.0.1 (`server.json`).
- Hosted catalogue: https://listingrail.com/apihub/

## Remote endpoint (no install)

- URL: `https://listingrail.com/apihub/mcp`
- Transport: Streamable HTTP (JSON-RPC 2.0)
- Auth header for `tools/call`: `Authorization: Bearer ahk_YOUR_APIHUB_KEY` (get a key at https://apihub.io/)
- Free tools without a key: `list_apihub_services`, `get_apihub_endpoint`

Config:

```json
{"mcpServers": {"apihub": {"type": "http", "url": "https://listingrail.com/apihub/mcp", "headers": {"Authorization": "Bearer ahk_YOUR_APIHUB_KEY"}}}}
```

## Local standard input/output

Run `docker build -t apihub .` and `docker run -i --rm -e APIHUB_API_KEY=ahk_YOUR_APIHUB_KEY apihub`, or `python server.py` with `APIHUB_API_KEY` set.

## Use

1. Call `list_apihub_services` to see the 16 services, endpoints, prices and OpenAPI 3.1 URLs.
2. Call `get_apihub_endpoint` with an actor slug (for example `reddit-archive-scraper`) for its input schema and example body.
3. Call the service tool, for example `apihub_reddit_posts_comments_archive`, with `{"endpoint": "reddit-archive-scraper", "input": {...}}`.

Nine services include 20 free calls a month on APIHub; ad-library-and-content-data, business-software-macro-crypto-data, developer-tools-datasets-crypto-data, jobs-data-boards-ats, open-data-research-sports, shopping-classifieds-game-catalog-data and social-music-creator-data are paid-only. After the free calls, APIHub bills the endpoint's per-request price to your APIHub account.
