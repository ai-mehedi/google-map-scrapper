"""
Google Maps Business Scraper
----------------------------
Scrapes business listings from Google Maps and exports to CSV.

Fields extracted:
    - Business Name
    - Category
    - Rating
    - Reviews Count
    - Address
    - Phone
    - Website
    - Google Maps URL

Usage:
    python scraper.py --query "restaurants" --location "New York" --limit 100

Tech:
    Python 3.10+, Playwright, Pandas
"""

import argparse
import csv
import time
from pathlib import Path

from playwright.sync_api import sync_playwright


def scrape_google_maps(query: str, location: str, limit: int = 100, output: str = "output.csv"):
    search_term = f"{query} in {location}"
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        page = context.new_page()

        print(f"[+] Searching: {search_term}")
        search_url = f"https://www.google.com/maps/search/{search_term.replace(' ', '+')}"
        page.goto(search_url, timeout=60000)
        page.wait_for_timeout(4000)

        try:
            consent = page.locator('button:has-text("Accept all"), button:has-text("Reject all"), button[aria-label*="Accept"]').first
            if consent.count() > 0:
                consent.click(timeout=3000)
                page.wait_for_timeout(2000)
        except Exception:
            pass

        page.wait_for_selector('div[role="feed"]', timeout=30000)
        page.wait_for_timeout(2000)

        feed = page.locator('div[role="feed"]')
        previous_count = 0
        stable_scrolls = 0

        print("[+] Scrolling to load listings...")
        while stable_scrolls < 5:
            feed.evaluate("el => el.scrollBy(0, 2000)")
            page.wait_for_timeout(2000)

            cards = page.locator('div[role="feed"] a.hfpxzc').all()
            current_count = len(cards)

            if current_count >= limit:
                break

            if current_count == previous_count:
                stable_scrolls += 1
            else:
                stable_scrolls = 0

            previous_count = current_count
            print(f"    loaded {current_count} listings...")

        cards = page.locator('div[role="feed"] a.hfpxzc').all()[:limit]
        print(f"[+] Found {len(cards)} listings. Extracting details...")

        for idx, card in enumerate(cards, start=1):
            try:
                card.click()
                page.wait_for_timeout(2500)

                name = _safe_text(page, 'h1.DUwDvf')
                rating = _safe_text(page, 'div.F7nice span[aria-hidden="true"]')
                reviews = _safe_text(page, 'div.F7nice span[aria-label*="reviews"]')
                if reviews:
                    reviews = reviews.strip("()").replace(",", "")
                category = _safe_text(page, 'button[jsaction*="category"]')
                address = _safe_attr(page, 'button[data-item-id="address"]', "aria-label")
                phone = _safe_attr(page, 'button[data-item-id^="phone"]', "aria-label")
                website = _safe_attr(page, 'a[data-item-id="authority"]', "href")
                url = page.url

                if address:
                    address = address.replace("Address: ", "")
                if phone:
                    phone = phone.replace("Phone: ", "")

                results.append({
                    "name": name,
                    "category": category,
                    "rating": rating,
                    "reviews_count": reviews,
                    "address": address,
                    "phone": phone,
                    "website": website,
                    "google_maps_url": url,
                })

                print(f"    [{idx}/{len(cards)}] {name}")

            except Exception as e:
                print(f"    [!] Skipped listing {idx}: {e}")
                continue

        browser.close()

    _save_csv(results, output)
    print(f"\n[✓] Done. {len(results)} records saved to {output}")
    return results


def _safe_text(page, selector: str) -> str:
    try:
        el = page.locator(selector).first
        if el.count() > 0:
            return el.inner_text(timeout=1500).strip()
    except Exception:
        pass
    return ""


def _safe_attr(page, selector: str, attr: str) -> str:
    try:
        el = page.locator(selector).first
        if el.count() > 0:
            value = el.get_attribute(attr, timeout=1500)
            return value.strip() if value else ""
    except Exception:
        pass
    return ""


def _save_csv(results: list, output: str):
    if not results:
        print("[!] No results to save.")
        return

    Path(output).parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Google Maps Business Scraper")
    parser.add_argument("--query", required=True, help='Search query, e.g. "restaurants"')
    parser.add_argument("--location", required=True, help='Location, e.g. "New York"')
    parser.add_argument("--limit", type=int, default=100, help="Max listings to scrape")
    parser.add_argument("--output", default="output.csv", help="Output CSV path")
    args = parser.parse_args()

    scrape_google_maps(args.query, args.location, args.limit, args.output)
