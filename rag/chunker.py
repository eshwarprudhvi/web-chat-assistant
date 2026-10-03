import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# LangChain official ecosystem imports
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from crawler.config import ROUTE_TO_FILENAME
from rag.models import Chunk, ChunkLink

# Directory paths
CLEANED_DIR = PROJECT_ROOT / "crawler" / "output" / "cleaned"
CHUNKS_DIR = PROJECT_ROOT / "rag" / "output" / "chunks"

# LangChain splitter configuration
# Preferred chunk size 600-700 characters with small 50-character overlap
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50

# Initialize official LangChain text splitter
splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", " ", ""],
    keep_separator=True,
)


def make_chunk_id(route: str, section_title: str, chunk_idx: int) -> str:
    """
    Generates a deterministic chunk ID.
    Example: 'resources_guides__creating_projects_and_sprints__01'
    """
    clean_route = route.strip("/").replace("/", "_")
    if not clean_route:
        clean_route = "home"

    clean_sec = re.sub(r"[^\w\s-]", "", section_title).strip().lower()
    clean_sec = re.sub(r"[-\s]+", "_", clean_sec)[:35].strip("_")
    if not clean_sec:
        clean_sec = "section"

    return f"{clean_route}__{clean_sec}__{chunk_idx:02d}"


def build_section_text(elements: List[Dict[str, Any]]) -> str:
    """
    Formats the elements of a semantic section into coherent text:
    - Headings are standalone lines.
    - List items are bulleted.
    - In-content links display readable text and target URL.
    - Badges/spans and paragraphs are separated cleanly.
    """
    lines: List[str] = []
    for el in elements:
        el_type = el.get("type", "")
        text = el.get("text", "").strip()
        if not text:
            continue

        if el_type == "heading":
            lines.append(text)
        elif el_type == "list_item":
            lines.append(f"• {text}")
        elif el_type == "link":
            url = el.get("url")
            if url:
                lines.append(f"{text} ({url})")
            else:
                lines.append(text)
        else:
            lines.append(text)

    return "\n\n".join(lines).strip()


def build_semantic_sections(
    cleaned_page: Dict[str, Any]
) -> Tuple[List[Document], int]:
    """
    Minimal website-specific structure builder:
    1. Reads cleaned page elements in document order.
    2. Builds the heading hierarchy (H1 -> H2 -> H3).
    3. Groups paragraphs, list items, and leading badges under their section.
    4. Wraps each coherent section into a LangChain Document with rich metadata.
    """
    url = cleaned_page.get("url", "")
    route = cleaned_page.get("route", "")
    page_title = cleaned_page.get("title", "")
    content_elements = cleaned_page.get("content", [])

    if not content_elements:
        return [], 0

    heading_stack: Dict[int, Optional[str]] = {lvl: None for lvl in range(1, 7)}
    badge_buffer: List[Dict[str, Any]] = []
    raw_sections: List[Tuple[str, Optional[str], List[Dict[str, Any]]]] = []

    current_title = "Overview"
    current_parent: Optional[str] = None
    current_elements: List[Dict[str, Any]] = []

    for i, el in enumerate(content_elements):
        el_type = el.get("type", "")

        # Lookahead: buffer leading badge spans that introduce an upcoming heading
        if el_type == "span":
            if i + 1 < len(content_elements) and content_elements[i + 1].get("type") == "heading":
                badge_buffer.append(el)
                continue
            if (
                i + 2 < len(content_elements)
                and content_elements[i + 1].get("type") == "span"
                and content_elements[i + 2].get("type") == "heading"
            ):
                badge_buffer.append(el)
                continue

        if el_type == "heading":
            if current_elements:
                raw_sections.append((current_title, current_parent, current_elements))

            lvl = el.get("level", 2)
            heading_text = el.get("text", "").strip()

            # Update heading hierarchy stack
            for deeper_lvl in range(lvl + 1, 7):
                heading_stack[deeper_lvl] = None
            heading_stack[lvl] = heading_text

            # Parent section is nearest higher-level heading in the stack
            parent: Optional[str] = None
            for higher_lvl in range(lvl - 1, 0, -1):
                if heading_stack[higher_lvl]:
                    parent = heading_stack[higher_lvl]
                    break

            current_title = heading_text
            current_parent = parent
            current_elements = badge_buffer + [el]
            badge_buffer = []
        else:
            current_elements.append(el)

    if current_elements:
        raw_sections.append((current_title, current_parent, current_elements))

    # Convert each raw section into a LangChain Document
    section_documents: List[Document] = []
    for sec_title, parent_sec, elements in raw_sections:
        page_text = build_section_text(elements)

        # Collect unique selectors preserving document order
        selectors: List[str] = []
        seen_selectors = set()
        for el in elements:
            sel = el.get("selector")
            if sel and sel not in seen_selectors:
                seen_selectors.add(sel)
                selectors.append(sel)

        # Collect action links
        links: List[Dict[str, str]] = []
        seen_links = set()
        for el in elements:
            if el.get("type") == "link" and el.get("url"):
                key = (el["text"], el["url"])
                if key not in seen_links:
                    seen_links.add(key)
                    links.append({"text": el["text"], "url": el["url"]})

        doc = Document(
            page_content=page_text,
            metadata={
                "route": route,
                "url": url,
                "page_title": page_title,
                "section_title": sec_title,
                "parent_section": parent_sec,
                "selectors": selectors,
                "links": links,
                "source_elements": elements,
            },
        )
        section_documents.append(doc)

    return section_documents, len(raw_sections)


def chunk_page_with_langchain(
    cleaned_page: Dict[str, Any]
) -> Tuple[List[Dict[str, Any]], int]:
    """
    Executes structure-aware semantic chunking:
    1. Builds semantic section Documents.
    2. Keeps small sections intact.
    3. Uses LangChain's RecursiveCharacterTextSplitter ONLY when a section exceeds CHUNK_SIZE.
    4. Generates deterministic chunk IDs and preserves metadata.
    """
    section_docs, section_count = build_semantic_sections(cleaned_page)
    final_chunks: List[Dict[str, Any]] = []
    chunk_counter = 1

    for doc in section_docs:
        meta = doc.metadata
        route = meta["route"]
        sec_title = meta["section_title"]

        # If section fits within CHUNK_SIZE, keep intact
        if len(doc.page_content) <= CHUNK_SIZE:
            sub_docs = [doc]
        else:
            # Oversized section: delegate splitting to LangChain's RecursiveCharacterTextSplitter
            sub_docs = splitter.split_documents([doc])

        for sub_doc in sub_docs:
            chunk_id = make_chunk_id(route, sec_title, chunk_counter)
            chunk_dict = {
                "chunk_id": chunk_id,
                "route": meta["route"],
                "url": meta["url"],
                "page_title": meta["page_title"],
                "section_title": meta["section_title"],
                "parent_section": meta["parent_section"],
                "content": sub_doc.page_content,
                "source_elements": meta["source_elements"],
                "selectors": meta["selectors"],
                "links": meta["links"],
            }
            final_chunks.append(chunk_dict)
            chunk_counter += 1

    return final_chunks, section_count


def route_sort_key(path: Path) -> int:
    """Sort files according to canonical route order in config.py."""
    for idx, (route, filename) in enumerate(ROUTE_TO_FILENAME.items()):
        if path.name == filename:
            return idx
    return 999


def process_all_pages() -> None:
    """
    Processes all cleaned pages in crawler/output/cleaned/, saves
    per-page chunks to rag/output/chunks/{filename}.json, and saves
    the aggregated dataset to rag/output/chunks/all_chunks.json.
    """
    if not CLEANED_DIR.exists():
        print(f"[-] Cleaned directory not found: {CLEANED_DIR}")
        return

    cleaned_files = sorted(list(CLEANED_DIR.glob("*.json")), key=route_sort_key)
    if not cleaned_files:
        print(f"[-] No cleaned JSON files found in {CLEANED_DIR}")
        return

    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    all_chunks: List[Dict[str, Any]] = []
    total_sections = 0
    page_stats: List[Tuple[str, str, int, int]] = []

    print("==================================================")
    print(f"Starting LangChain Semantic Chunking for {len(cleaned_files)} Pages")
    print("==================================================")

    for file_path in cleaned_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                cleaned_data = json.load(f)

            route = cleaned_data.get("route", f"/{file_path.stem}")
            chunks, sec_count = chunk_page_with_langchain(cleaned_data)

            # Save individual page chunk file
            out_file = CHUNKS_DIR / file_path.name
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(chunks, f, indent=2, ensure_ascii=False)

            all_chunks.extend(chunks)
            total_sections += sec_count
            page_stats.append((route, file_path.name, sec_count, len(chunks)))

            print(f"  [+] Chunked {file_path.name} ({route}): {sec_count} section(s) → {len(chunks)} chunk(s)")

        except Exception as e:
            print(f"  [-] Error chunking {file_path.name}: {e}")

    # Save aggregated all_chunks.json
    all_chunks_file = CHUNKS_DIR / "all_chunks.json"
    with open(all_chunks_file, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, indent=2, ensure_ascii=False)

    print("\n==================================================")
    print("CHUNKING SUMMARY")
    print("==================================================")
    print(f"Total pages processed: {len(cleaned_files)}")
    print(f"Total sections created: {total_sections}")
    print(f"Total chunks created:   {len(all_chunks)}")

    print("\nPages:")
    for route, filename, s_count, c_count in page_stats:
        print(f"✓ {route:22} → {c_count} chunks")

    print("\nOutput directory:")
    print(f"  {CHUNKS_DIR}")
    print(f"  Aggregated file: {all_chunks_file.name} ({len(all_chunks)} total chunks)")
    print("==================================================")


def main():
    process_all_pages()


if __name__ == "__main__":
    main()
