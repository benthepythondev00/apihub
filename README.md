# APIHub MCP Server: 16 Data Services, 398 Endpoints

MCP server for the 16 APIHub data services (398 POST endpoints) published by benthepythondev: Reddit archive, real estate listings, jobs, social and creator data, reviews, travel and transit, business leads, crypto, developer tools, open data and ad library data.

Two free discovery tools (`list_apihub_services`, `get_apihub_endpoint`) and one tool per APIHub service. Each service tool selects an endpoint actor and POSTs its JSON body to `https://proxy.apihub.io/<service>/<endpoint path>` with your APIHub API key. No data is cached or stored.

## Quick start

Local standard input/output:

```json
{
  "mcpServers": {
    "apihub": {
      "command": "python",
      "args": ["server.py"],
      "env": {
        "APIHUB_API_KEY": "ahk_YOUR_APIHUB_KEY"
      }
    }
  }
}
```

Docker:

```bash
docker build -t apihub .
docker run -i --rm -e APIHUB_API_KEY=ahk_YOUR_APIHUB_KEY apihub
```

Hosted Streamable HTTP endpoint on Listingrail: `https://listingrail.com/apihub/mcp` (send `Authorization: Bearer ahk_YOUR_APIHUB_KEY` on `tools/call`; `initialize`, `tools/list`, `list_apihub_services` and `get_apihub_endpoint` need no key).

## Tools

| Tool | What it does | Cost |
|---|---|---|
| `list_apihub_services` | Lists the 16 services with slugs, descriptions, endpoints, per-request prices, free monthly call allowance and OpenAPI 3.1 URLs | Free |
| `get_apihub_endpoint` | Returns the description, input schema, example JSON body, price and proxy URL for one endpoint actor slug | Free |
| `apihub_<service>` (16 tools) | Calls one endpoint of that service with `{endpoint, input}` | Per-request price on your APIHub account |

Get an APIHub API key at [apihub.io](https://apihub.io/). Nine services include 20 free calls a month, then bill the per-request price shown in the endpoint schema; ad-library-and-content-data, business-software-macro-crypto-data, developer-tools-datasets-crypto-data, jobs-data-boards-ats, open-data-research-sports, shopping-classifieds-game-catalog-data and social-music-creator-data are paid-only. Empty or failed reads follow APIHub's billing.

## Manifest and client configs

- MCP manifest: `https://listingrail.com/apihub/.well-known/mcp.json` and `.well-known/mcp.json` in this repository. It lists all 18 tools with argument schemas, 8 example prompts, the transport and auth rules, and a real keyless free sample call captured on 2026-12-23.
- Official MCP Registry entry: `io.github.benthepythondev00/apihub` v1.0.1 (`server.json`).
- Glama connector: https://glama.ai/mcp/connectors/io.github.benthepythondev00/apihub

Claude Desktop (`claude_desktop_config.json`), Cursor (`~/.cursor/mcp.json`) and any Streamable HTTP client:

```json
{
  "mcpServers": {
    "apihub": {
      "url": "https://listingrail.com/apihub/mcp",
      "headers": { "Authorization": "Bearer ahk_YOUR_APIHUB_KEY" }
    }
  }
}
```

Claude Code:

```bash
claude mcp add --transport http apihub https://listingrail.com/apihub/mcp --header "Authorization: Bearer ahk_YOUR_APIHUB_KEY"
```

Codex (`~/.codex/config.toml`):

```toml
[mcp_servers.apihub]
url = "https://listingrail.com/apihub/mcp"
http_headers = { Authorization = "Bearer ahk_YOUR_APIHUB_KEY" }
```

## Services

| Service | Tool | Endpoints | Per request | Free monthly calls |
|---|---|---|---|---|
| Ad Library API: Facebook, Instagram, LinkedIn, Google Ads, ads.txt, Framer, Substack, Openverse | `apihub_ad_library_and_content_data` | 8 | $0.001689 to $0.027000 | 0 |
| Business Leads and Contact Data API: Google Maps, LinkedIn, Gelbe Seiten, Websites | `apihub_business_leads_contacts_data` | 19 | $0.002223 to $0.036320 | 20 |
| Business, Software, Crypto & Open Data API: 40 Sources | `apihub_business_software_macro_crypto_data` | 40 | $0.000900 to $0.027000 | 0 |
| Cars, Used Vehicles & Salvage Auction Data API: Cars.com, AutoScout24, IAAI | `apihub_cars_vehicles_salvage_auction_data` | 3 | $0.002969 to $0.008725 | 20 |
| Sports Scores & Tennis Data API: Cricbuzz Cricket, Flashscore Live Scores, ATP & WTA | `apihub_cricket_live_scores_scorecards_data` | 3 | $0.002712 to $0.006489 | 20 |
| Developer Tools, Public Data & Market API: RDAP, HuggingFace, NASA, NHL, Jobs | `apihub_developer_tools_datasets_crypto_data` | 77 | $0.001423 to $0.013140 | 0 |
| Jobs Data API: The Muse, Remote Boards, ATS and Career Sites | `apihub_jobs_data_boards_ats` | 37 | $0.002312 to $0.027000 | 0 |
| Open Data & Science API: WHO Health, V&A Museum, Sleeper NFL, RxNav, USGS, Weather, Sports | `apihub_open_data_research_sports` | 38 | $0.001956 to $0.018000 | 0 |
| Real Estate Listings API: Zillow, Zumper, Rightmove, Idealista & More | `apihub_real_estate_listings_data` | 35 | $0.000900 to $0.025978 | 20 |
| Reddit Archive & Data API: Historical Reddit Posts, Comments, Search | `apihub_reddit_posts_comments_archive` | 6 | $0.005000 to $0.222223 | 20 |
| Reviews, Flights and Transit Data | `apihub_reviews_travel_transit_data` | 19 | $0.000900 to $0.004489 | 20 |
| Search, Trends, Keywords & SEO Data API: Google Images, Trends, Pinterest, Shopify, DNS | `apihub_search_trends_keywords_seo_data` | 6 | $0.002134 to $0.004500 | 20 |
| Shopping, Classifieds, Trading Cards & App Directory Data API: 30 Sources | `apihub_shopping_classifieds_game_catalog_data` | 30 | $0.000900 to $0.027000 | 0 |
| Social, Ads and Web Tools Data API: Instagram, TikTok, Facebook, Threads, Douyin | `apihub_social_ads_web_tools_data` | 43 | $0.001645 to $0.093738 | 20 |
| Social, Creator & Culture Data API: Telegram, X, Pinterest, Snapchat, Bilibili, Anime, Museums | `apihub_social_music_creator_data` | 32 | $0.000900 to $0.025650 | 0 |
| Stock Market and SEC Filings Data API: Yahoo Finance quotes, fundamentals, EDGAR filings | `apihub_stock_market_sec_filings_data` | 2 | $0.005000 to $0.005023 | 20 |

See `catalogue.json` for every endpoint, its input schema, example body and exact per-request price. The hosted catalogue is at `https://listingrail.com/apihub/` with `apis.json`, `llms.txt`, `README.md` and an OpenAPI 3.1 spec for each service.

## Example call

Free keyless call (no API key) that returns the endpoint schema, example body and price:

```bash
curl -s https://listingrail.com/apihub/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_apihub_endpoint","arguments":{"endpoint":"reddit-archive-scraper"}}}'
```

Tool arguments:

```json
{"tool": "get_apihub_endpoint", "arguments": {"endpoint": "reddit-archive-scraper"}}
```

Then call it:

```json
{
  "tool": "apihub_reddit_posts_comments_archive",
  "arguments": {
    "endpoint": "reddit-archive-scraper",
    "input": {"subreddits": ["Python"], "afterDate": "2024-01-01", "beforeDate": "2024-01-05", "maxPosts": 5}
  }
}
```

The same call over REST:

```bash
curl -X POST https://proxy.apihub.io/reddit-posts-comments-archive/benthepythondev~reddit-archive-scraper/run-sync-get-dataset-items \
  -H "Authorization: Bearer ahk_YOUR_APIHUB_KEY" \
  -H "Content-Type: application/json" \
  -d '{"subreddits":["Python"],"afterDate":"2024-01-01","beforeDate":"2024-01-05","maxPosts":5}'
```

## Limits and notes

- The server sends only the endpoint actor and JSON body you pass, validated against the endpoint's committed input schema.
- `initialize`, `tools/list`, `list_apihub_services` and `get_apihub_endpoint` work without an API key.
- Calls can take up to 180 seconds; upstream HTTP errors are returned as tool errors with the status and response.
- These are independent data APIs published by benthepythondev on APIHub, not affiliated with or endorsed by the websites they read. Respect each source's terms and handle personal data lawfully.
- APIHub listing: https://apihub.io/marketplace ; hosted docs: https://listingrail.com/apihub/
