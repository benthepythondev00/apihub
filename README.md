# APIHub MCP Server: 15 Data Services, 218 Endpoints

MCP server for the 15 APIHub data services (218 POST endpoints) published by benthepythondev: Reddit archive, real estate listings, jobs, social and creator data, reviews, travel and transit, business leads, crypto, developer tools and open data.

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
| `list_apihub_services` | Lists the 15 services with slugs, descriptions, endpoints, per-request prices, free monthly call allowance and OpenAPI 3.1 URLs | Free |
| `get_apihub_endpoint` | Returns the description, input schema, example JSON body, price and proxy URL for one endpoint actor slug | Free |
| `apihub_<service>` (15 tools) | Calls one endpoint of that service with `{endpoint, input}` | Per-request price on your APIHub account |

Get an APIHub API key at [apihub.io](https://apihub.io/). Every active service includes 20 free calls a month per service, then bills the per-request price shown in the endpoint schema. Empty or failed reads follow APIHub's billing.

## Services

| Service | Tool | Endpoints | Per request |
|---|---|---|---|
| Business Leads and Contact Data API | `apihub_business_leads_contacts_data` | 17 | $0.003067 to $0.036320 |
| Business, Software, Macro & Crypto Data API | `apihub_business_software_macro_crypto_data` | 20 | $0.002089 to $0.021645 |
| Cars, Used Vehicles & Salvage Auction Data API | `apihub_cars_vehicles_salvage_auction_data` | 3 | $0.002969 to $0.008725 |
| Cricket Live Scores & Scorecards Data API | `apihub_cricket_live_scores_scorecards_data` | 1 | $0.002756 |
| Developer Tools, Datasets & Market Data API | `apihub_developer_tools_datasets_crypto_data` | 20 | $0.001423 to $0.010134 |
| Jobs Data API | `apihub_jobs_data_boards_ats` | 33 | $0.002312 to $0.027000 |
| Open Data, Research & Sports API | `apihub_open_data_research_sports` | 5 | $0.002178 to $0.018000 |
| Real Estate Listings API | `apihub_real_estate_listings_data` | 20 | $0.000900 to $0.025978 |
| Reddit Archive & Data API | `apihub_reddit_posts_comments_archive` | 5 | $0.005000 to $0.024178 |
| Reviews, Flights and Transit Data | `apihub_reviews_travel_transit_data` | 19 | $0.000900 to $0.004489 |
| Search, Trends, Keywords & SEO Data API | `apihub_search_trends_keywords_seo_data` | 6 | $0.002134 to $0.004500 |
| Shopping, Classifieds and Game Catalog Data | `apihub_shopping_classifieds_game_catalog_data` | 20 | $0.001912 to $0.018135 |
| Social, Ads and Web Tools Data API | `apihub_social_ads_web_tools_data` | 36 | $0.001645 to $0.093738 |
| Social and Creator Data API | `apihub_social_music_creator_data` | 11 | $0.001778 to $0.009000 |
| Stock Market and SEC Filings Data API | `apihub_stock_market_sec_filings_data` | 2 | $0.005000 to $0.005023 |

See `catalogue.json` for every endpoint, its input schema, example body and exact per-request price. The hosted catalogue is at `https://listingrail.com/apihub/` with `apis.json`, `llms.txt`, `README.md` and an OpenAPI 3.1 spec for each service.

## Example call

First get the endpoint schema:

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
