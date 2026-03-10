"""Base article data structure."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Article:
    """Represents a fetched article or post."""

    title: str
    url: str
    source: str
    source_category: str = "general"
    published_at: Optional[datetime] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    author: Optional[str] = None
    tags: list[str] = field(default_factory=list)
    relevance_score: int = 0
    ai_summary: Optional[str] = None
    ai_category: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "url": self.url,
            "source": self.source,
            "source_category": self.source_category,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "summary": self.summary,
            "content": self.content,
            "author": self.author,
            "tags": self.tags,
            "relevance_score": self.relevance_score,
            "ai_summary": self.ai_summary,
            "ai_category": self.ai_category,
        }
