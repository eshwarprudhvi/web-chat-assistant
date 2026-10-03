from pathlib import Path
import os

# Base URL of the website to crawl
BASE_URL = os.getenv("CRAWLER_BASE_URL", "http://localhost:3000")

# Explicit mapping of known public and authentication routes to their output filenames
ROUTE_TO_FILENAME = {
    "/": "home.json",
    "/features": "features.json",
    "/pricing": "pricing.json",
    "/about": "about.json",
    "/contact": "contact.json",
    "/resources": "resources.json",
    "/resources/blog": "resources_blog.json",
    "/resources/guides": "resources_guides.json",
    "/resources/help": "resources_help.json",
    "/login": "login.json",
    "/signup": "signup.json",
}

# The ordered list of the 11 known routes
ROUTES = list(ROUTE_TO_FILENAME.keys())

# Output directory for saving page JSON files
CRAWLER_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = CRAWLER_DIR / "output" / "pages"
