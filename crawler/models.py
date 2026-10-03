from typing import List, Optional
from pydantic import BaseModel, Field


class PageElement(BaseModel):
    """
    Represents an individual meaningful rendered DOM text element.
    Preserves element type, clean visible text, and DOM location context.
    """
    type: str = Field(description="Element type: heading, paragraph, span, list_item, link, or button")
    text: str = Field(description="Visible rendered text of the element")
    level: Optional[int] = Field(default=None, description="Heading level 1-6 (headings only)")
    url: Optional[str] = Field(default=None, description="Destination URL (links only)")
    selector: Optional[str] = Field(default=None, description="CSS selector identifying element location in the DOM")
    element_id: Optional[str] = Field(default=None, description="HTML id attribute of the element if present")


class CrawledPage(BaseModel):
    """
    Structured data model for a crawled web page.
    Primary content representation is the ordered list of structured DOM elements.
    """
    url: str = Field(description="Full URL of the crawled page")
    route: str = Field(description="Relative route of the page, e.g. '/'")
    title: str = Field(description="Page title from <title> tag")
    elements: List[PageElement] = Field(default_factory=list, description="Extracted DOM elements in document order")
    content: Optional[str] = Field(default=None, description="Derived text content from all structured elements")
