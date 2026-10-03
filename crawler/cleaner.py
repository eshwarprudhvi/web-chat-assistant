import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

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

# Directory paths
RAW_PAGES_DIR = PROJECT_ROOT / "crawler" / "output" / "pages"
CLEANED_PAGES_DIR = PROJECT_ROOT / "crawler" / "output" / "cleaned"


def is_ui_noise(element: Dict[str, Any]) -> bool:
    """
    Identifies obvious global UI noise that should not be in knowledge content or navigation:
    - 'Ask AI' widget / assistant launcher button
    - Footer navigation category headings (e.g. 'PRODUCT', 'RESOURCES', 'COMPANY')
    - Footer non-link boilerplate text (e.g. copyright, platform tagline, SLA badge)
    """
    text = element.get("text", "").strip()
    selector = element.get("selector", "")
    el_type = element.get("type", "")

    # Assistant widget launcher button
    if text.lower() == "ask ai":
        return True

    # Footer navigation section headers and non-link boilerplate text
    if "#public-footer" in selector:
        # Footer section headings like 'PRODUCT', 'RESOURCES', 'COMPANY'
        if el_type == "heading" or text in ("PRODUCT", "RESOURCES", "COMPANY"):
            return True
        # Footer branding tagline and SLA status badge
        if el_type in ("paragraph", "span") and not element.get("url"):
            return True

    return False


def is_navigation_element(element: Dict[str, Any]) -> bool:
    """
    Identifies global and hierarchy navigation elements using selector metadata:
    - Global header navigation links (#public-header, #nav-login-btn, #nav-signup-btn)
    - Breadcrumb navigation (nav > a, nav > span)
    - Global footer navigation links (#public-footer links)

    Page-specific links within main content (e.g. CTA buttons, in-text documentation links)
    do NOT match these selectors and are preserved in content.
    """
    selector = element.get("selector", "")
    element_id = element.get("element_id", "")
    url = element.get("url")

    # Global header navigation links
    if "#public-header" in selector or element_id in ("nav-login-btn", "nav-signup-btn"):
        return True

    # Breadcrumb navigation inside page root
    if "nav > a" in selector or "nav > span" in selector:
        return True

    # Global footer navigation links
    if "#public-footer" in selector and url:
        return True

    return False


def clean_page_data(raw_data: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
    """
    Separates raw crawler elements into:
    - 'content': Main knowledge elements (headings, paragraphs, instructional spans,
                 list items, and page-specific contextual action links).
    - 'navigation': Global header, footer, and breadcrumb navigation targets.
    Filters out obvious global UI noise.

    Returns:
        (cleaned_dict, filtered_count)
    """
    elements = raw_data.get("elements", [])

    content_elements: List[Dict[str, Any]] = []
    navigation_elements: List[Dict[str, Any]] = []
    filtered_count: int = 0

    for el in elements:
        # 1. Filter out obvious UI noise
        if is_ui_noise(el):
            filtered_count += 1
            continue

        # 2. Check for global/breadcrumb navigation elements
        if is_navigation_element(el):
            nav_item: Dict[str, Any] = {
                "text": el["text"],
            }
            if el.get("url"):
                nav_item["url"] = el["url"]
            if el.get("selector"):
                nav_item["selector"] = el["selector"]
            if el.get("element_id"):
                nav_item["element_id"] = el["element_id"]

            navigation_elements.append(nav_item)
            continue

        # 3. Otherwise, element belongs to main page knowledge content
        content_item: Dict[str, Any] = {
            "type": el["type"],
            "text": el["text"],
        }
        if el.get("level") is not None:
            content_item["level"] = el["level"]
        if el.get("url"):
            content_item["url"] = el["url"]
        if el.get("selector"):
            content_item["selector"] = el["selector"]
        if el.get("element_id"):
            content_item["element_id"] = el["element_id"]

        content_elements.append(content_item)

    cleaned_data = {
        "url": raw_data.get("url"),
        "route": raw_data.get("route"),
        "title": raw_data.get("title"),
        "content": content_elements,
        "navigation": navigation_elements,
    }

    return cleaned_data, filtered_count


from crawler.config import ROUTE_TO_FILENAME, ROUTES


def route_sort_key(path: Path) -> int:
    """Sort files according to canonical route order in config.py."""
    for idx, (route, filename) in enumerate(ROUTE_TO_FILENAME.items()):
        if path.name == filename:
            return idx
    return 999


def clean_all_pages() -> None:
    """
    Discovers and processes all JSON files in crawler/output/pages/.
    Generates corresponding cleaned JSON files in crawler/output/cleaned/.
    Raw crawler files are never modified or overwritten.
    """
    if not RAW_PAGES_DIR.exists():
        print(f"[-] Raw pages directory not found: {RAW_PAGES_DIR}")
        return

    raw_files = sorted(list(RAW_PAGES_DIR.glob("*.json")), key=route_sort_key)
    if not raw_files:
        print(f"[-] No raw JSON files found in {RAW_PAGES_DIR}")
        return

    CLEANED_PAGES_DIR.mkdir(parents=True, exist_ok=True)

    successful_routes: List[str] = []
    failed_routes: List[Dict[str, str]] = []

    total_raw_elements = 0
    total_content_elements = 0
    total_navigation_elements = 0
    total_filtered_elements = 0

    print("==================================================")
    print(f"Starting Cleaning for {len(raw_files)} Pages")
    print("==================================================")

    for raw_file in raw_files:
        try:
            with open(raw_file, "r", encoding="utf-8") as f:
                raw_data = json.load(f)

            route = raw_data.get("route", f"/{raw_file.stem}")
            raw_elements = raw_data.get("elements", [])
            raw_count = len(raw_elements)

            cleaned_data, filtered_count = clean_page_data(raw_data)

            output_file = CLEANED_PAGES_DIR / raw_file.name
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(cleaned_data, f, indent=2, ensure_ascii=False)

            content_count = len(cleaned_data.get("content", []))
            nav_count = len(cleaned_data.get("navigation", []))

            total_raw_elements += raw_count
            total_content_elements += content_count
            total_navigation_elements += nav_count
            total_filtered_elements += filtered_count

            successful_routes.append(route)
            print(f"  [+] Cleaned {raw_file.name} ({route}): {content_count} content, {nav_count} nav, {filtered_count} filtered")

        except Exception as e:
            failed_routes.append({
                "file": raw_file.name,
                "route": raw_file.stem,
                "error": str(e)
            })
            print(f"  [-] Failed to clean {raw_file.name}: {e}")

    # Summary matching requested format
    print("\nCleaning completed\n")
    print("Total pages:")
    print(len(raw_files))
    print("\nSuccessful:")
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

    print("\nAggregate counts:")
    print(f"Total raw elements: {total_raw_elements}")
    print(f"Total content elements: {total_content_elements}")
    print(f"Total navigation elements: {total_navigation_elements}")
    print(f"Total filtered elements: {total_filtered_elements}")
    print("==================================================")


def main():
    clean_all_pages()


if __name__ == "__main__":
    main()
