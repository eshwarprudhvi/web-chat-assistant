import json
import re
import sys
from pathlib import Path
from typing import Dict, List
from urllib.parse import urljoin

# Ensure UTF-8 output on Windows consoles to support checkmark characters
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from playwright.sync_api import Page, sync_playwright

from crawler.config import BASE_URL, OUTPUT_DIR, ROUTE_TO_FILENAME, ROUTES
from crawler.models import CrawledPage, PageElement


def clean_text(raw_text: str) -> str:
    """Normalize internal whitespaces and strip leading/trailing whitespace."""
    return re.sub(r"\s+", " ", raw_text).strip()


def extract_page_elements(page: Page) -> List[PageElement]:
    """
    Extracts structured DOM elements using Playwright:
    - headings (h1 to h6)
    - paragraphs (p)
    - spans (meaningful standalone spans)
    - list items (li)
    - links (a)
    - buttons (button)
    Preserves selectors, element IDs, and link URLs.
    Avoids duplicate nested text.
    """
    elements_data = page.evaluate("""() => {
        function getSimpleSelector(el) {
            if (el.id) return '#' + el.id;

            let current = el.parentElement;
            let ancestorId = null;
            while (current && current !== document.body && current !== document.documentElement) {
                if (current.id) {
                    ancestorId = '#' + current.id;
                    break;
                }
                current = current.parentElement;
            }

            const tag = el.tagName.toLowerCase();
            const parent = el.parentElement;
            const parentTag = parent ? parent.tagName.toLowerCase() : '';

            if (ancestorId) {
                return `${ancestorId} ${parentTag ? parentTag + ' > ' : ''}${tag}`;
            }

            const landmark = el.closest('header, nav, main, section, footer, article, aside');
            if (landmark && landmark !== el) {
                const landmarkTag = landmark.tagName.toLowerCase();
                return `${landmarkTag} ${parentTag && parentTag !== landmarkTag ? parentTag + ' > ' : ''}${tag}`;
            }

            return parentTag ? `${parentTag} > ${tag}` : tag;
        }

        const candidates = Array.from(document.querySelectorAll('h1, h2, h3, h4, h5, h6, p, span, li, a, button'));
        const results = [];

        for (const el of candidates) {
            const style = window.getComputedStyle(el);
            if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') {
                continue;
            }

            const rawText = (el.innerText || el.textContent || '').trim();
            if (!rawText) continue;

            const tag = el.tagName.toLowerCase();

            // ==========================================================
            // SPAN DEDUPLICATION:
            // Skip spans nested inside containers (h1-h6, p, li, a, button).
            // Example: <a><span>Text</span></a> -> link only
            //          <button><span>Text</span></button> -> button only
            // Standalone spans (badges, tags, chips) are preserved.
            // ==========================================================
            if (tag === 'span') {
                if (el.closest('h1, h2, h3, h4, h5, h6, p, li, a, button')) {
                    continue;
                }
                if (el.parentElement && el.parentElement.closest('span')) {
                    continue;
                }
            }

            // ==========================================================
            // PARAGRAPH IN LIST ITEM DEDUPLICATION:
            // If <p> is inside <li> and has identical text, <li> already captures it.
            // ==========================================================
            if (tag === 'p' && el.closest('li')) {
                const parentLi = el.closest('li');
                if (parentLi && (parentLi.innerText || '').trim() === rawText) {
                    continue;
                }
            }

            // ==========================================================
            // LIST ITEM WRAPPING ANCHOR/BUTTON DEDUPLICATION:
            // If <li> exclusively wraps an <a> or <button> with identical text,
            // let the interactive element represent it.
            // ==========================================================
            if (tag === 'li') {
                const childInteractive = el.querySelector('a, button');
                if (childInteractive && (childInteractive.innerText || '').trim() === rawText) {
                    continue;
                }
            }

            let type = 'paragraph';
            let level = null;
            let url = null;

            if (tag.startsWith('h') && tag.length === 2) {
                type = 'heading';
                level = parseInt(tag[1], 10);
            } else if (tag === 'p') {
                type = 'paragraph';
            } else if (tag === 'span') {
                type = 'span';
            } else if (tag === 'li') {
                type = 'list_item';
            } else if (tag === 'a') {
                type = 'link';
                url = el.href || null;
            } else if (tag === 'button') {
                type = 'button';
            }

            results.push({
                type: type,
                text: rawText.replace(/\\s+/g, ' '),
                level: level,
                url: url,
                selector: getSimpleSelector(el),
                element_id: el.id || null
            });
        }

        return results;
    }""")

    return [
        PageElement(
            type=item["type"],
            text=clean_text(item["text"]),
            level=item.get("level"),
            url=item.get("url"),
            selector=item.get("selector"),
            element_id=item.get("element_id"),
        )
        for item in elements_data
    ]


def clean_output_directory(expected_filenames: List[str]) -> None:
    """Removes obsolete files from the output directory to keep only current route files."""
    if not OUTPUT_DIR.exists():
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        return

    expected_set = set(expected_filenames)
    for existing_file in OUTPUT_DIR.glob("*.json"):
        if existing_file.name not in expected_set:
            existing_file.unlink()


def crawl_known_routes() -> None:
    """
    Crawls all known public and authentication routes defined in ROUTES.
    Reuses a single browser instance.
    Generates one structured JSON file per route using ROUTE_TO_FILENAME.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    expected_files = list(ROUTE_TO_FILENAME.values())
    clean_output_directory(expected_files)

    successful_routes: List[str] = []
    failed_routes: List[Dict[str, str]] = []

    print("==================================================")
    print(f"Crawling {len(ROUTES)} Known Routes from: {BASE_URL}")
    print("==================================================")

    # Reuse one Playwright browser process, context, and page
    with sync_playwright() as playwright:
        print("[*] Launching Chromium browser...")
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        try:
            for index, route in enumerate(ROUTES, start=1):
                # Construct target URL
                normalized_route = route.rstrip("/") if route != "/" else "/"
                target_url = urljoin(BASE_URL, normalized_route)
                filename = ROUTE_TO_FILENAME[route]

                print(f"[*] [{index}/{len(ROUTES)}] Crawling: {normalized_route} -> {filename}")

                try:
                    # Navigate and wait for React to finish rendering
                    page.goto(target_url, wait_until="networkidle", timeout=30000)
                    page.wait_for_selector("body", timeout=5000)

                    title = page.title().strip()
                    elements = extract_page_elements(page)
                    derived_content = "\n\n".join(e.text for e in elements)

                    # Construct CrawledPage model
                    page_model = CrawledPage(
                        url=target_url,
                        route=normalized_route,
                        title=title,
                        elements=elements,
                        content=derived_content,
                    )

                    # Save JSON file
                    output_file = OUTPUT_DIR / filename
                    data_dict = page_model.model_dump(exclude_none=True)

                    with open(output_file, "w", encoding="utf-8") as f:
                        json.dump(data_dict, f, indent=2, ensure_ascii=False)

                    successful_routes.append(normalized_route)
                    print(f"    [+] Saved: {filename} ({len(elements)} elements)")

                except Exception as e:
                    print(f"    [-] Error on route {normalized_route}: {e}")
                    failed_routes.append({
                        "route": normalized_route,
                        "url": target_url,
                        "error": str(e)
                    })

        finally:
            print("[*] Closing browser cleanly...")
            browser.close()

    # Print summary matching requested format
    print("\nCrawl completed\n")
    print("Successful:")
    print(len(successful_routes))
    print("\nFailed:")
    print(len(failed_routes))

    print("\nPages:")
    for r in successful_routes:
        print(f"✓ {r}")

    if failed_routes:
        for fr in failed_routes:
            print(f"✗ {fr['route']}")
            print(f"  Error: {fr['error']}")


def main():
    crawl_known_routes()


if __name__ == "__main__":
    main()
