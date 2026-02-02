---
name: apify
description: "Scrape web data at scale using Apify actors. Run Google Maps scraper, LinkedIn extractor, and 3,000+ other automation actors."
metadata:
  {
    "openclaw":
      {
        "emoji": "🕷️",
        "requires": { "env": ["APIFY_API_KEY"], "bins": ["curl"] },
        "install":
          [
            {
              "id": "npm",
              "kind": "npm",
              "package": "apify-cli",
              "bins": ["apify"],
              "label": "Install Apify CLI",
            },
          ],
      },
  }
---

# Apify Skill

Scrape web data at scale using Apify's serverless actors. Perfect for lead generation, market research, and automation.

## Setup

1. Get your API key from https://console.apify.com/account/integrations
2. Store it: `export APIFY_API_KEY=your_key_here`

## Quick Start

### Run Google Maps Scraper

```bash
# Search for dental offices in Atlanta
python3 ~/.openclaw/workspace/skills/apify/scripts/run_actor.py \
  --actor apify/google-maps-scraper \
  --input '{"searchStrings": ["dental offices Atlanta GA"], "maxCrawledPlaces": 50}'
```

### Run LinkedIn Profile Scraper

```bash
python3 ~/.openclaw/workspace/skills/apify/scripts/run_actor.py \
  --actor apify/linkedin-profile-scraper \
  --input '{"profileUrls": [{"url": "https://www.linkedin.com/in/username"}]}'
```

### List Available Actors

```bash
python3 ~/.openclaw/workspace/skills/apify/scripts/list_actors.py --search "google maps"
```

### Check Run Status

```bash
python3 ~/.openclaw/workspace/skills/apify/scripts/get_results.py --run-id RUN_ID
```

## Common Use Cases

**Lead Generation:**
- Google Maps Scraper: Extract business contacts
- Yelp Scraper: Get reviews and business info
- LinkedIn Search: Find decision makers

**Market Research:**
- Website Content Crawler: Analyze competitor sites
- Social Media Scrapers: Track mentions and trends
- News Aggregators: Monitor industry news

**Data Enrichment:**
- Email Finders: Get contact details
- Phone Number Extractors: Build call lists
- Address Validators: Clean location data

## Python API

```python
from skills.apify.client import ApifyClient

client = ApifyClient()

# Run Google Maps scraper
run = client.run_actor(
    actor_id="apify/google-maps-scraper",
    input_data={
        "searchStrings": ["medical offices South Atlanta"],
        "maxCrawledPlaces": 100
    }
)

# Get results
results = client.get_run_results(run["id"])
for item in results:
    print(item["title"], item["phone"], item["address"])
```

## Cost Management

Track your Apify usage in the dashboard:
https://console.apify.com/billing

Most actors charge by compute unit ($0.40/CU). Monitor costs with:

```bash
python3 ~/.openclaw/workspace/skills/apify/scripts/usage_report.py
```
