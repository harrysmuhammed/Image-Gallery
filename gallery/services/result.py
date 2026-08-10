from dataclasses import dataclass
from typing import Optional


@dataclass
class ImageResult:
    image_key: int
    content: Optional[bytes]
    content_type: Optional[str]
    failed: bool = False
    url: Optional[str] = None