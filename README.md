# Google Maps Business Scraper

A production-grade web scraper that extracts business listings from Google Maps and exports them to CSV — ready for lead generation, market research, or competitor analysis.

## Demo Output

Scraped **500 restaurants in New York City** in under 12 minutes. Sample data (100 rows) included in [`sample_output.csv`](sample_output.csv).

![Sample Output](screenshot.png)

## Features

- Scrapes any business type in any city worldwide
- Extracts 8 fields per listing: name, category, rating, reviews count, address, phone, website, Google Maps URL
- Smart scrolling that stops when listings stop loading
- Exports clean CSV — ready for Excel, Sheets, or CRM import
- Headless or visible browser mode
- Error handling for missing fields (e.g., businesses without websites)

## Tech Stack

- **Python 3.10+**
- **Playwright** (browser automation)
- **Pandas / CSV** (data handling)

## Installation

```bash
pip install playwright
playwright install chromium
```

## Usage

```bash
python scraper.py --query "restaurants" --location "New York" --limit 100
```

**Arguments:**
- `--query` — business type (e.g., `"dentists"`, `"coffee shops"`, `"law firms"`)
- `--location` — city or area (e.g., `"London"`, `"Austin, TX"`)
- `--limit` — max listings to scrape (default: 100)
- `--output` — output CSV path (default: `output.csv`)

## Sample Output

| name | category | rating | reviews_count | phone | website |
|---|---|---|---|---|---|
| Joe's Pizza | Pizza restaurant | 4.5 | 8203 | +1 212-366-1182 | joespizzanyc.com |
| Katz's Delicatessen | Deli | 4.5 | 47851 | +1 212-254-2246 | katzsdelicatessen.com |

## Use Cases

- **Lead generation** — build targeted B2B prospect lists
- **Market research** — analyze competitor density in any area
- **Real estate** — map business density for commercial property analysis
- **CRM enrichment** — verify and enrich existing business contact data

## Scaling to Production

For larger jobs (10,000+ listings) I extend this with:
- Residential proxy rotation (Bright Data, Oxylabs)
- Async workers for parallel city/query scraping
- PostgreSQL storage with deduplication
- Email enrichment via Hunter.io / Apollo
- REST API delivery instead of static CSV

## Author

Built by a senior full-stack developer specializing in web scraping, anti-bot bypass, and data automation. Available for custom scraping projects on Upwork.
