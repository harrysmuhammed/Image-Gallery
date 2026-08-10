from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ImageOptions:
    size: str = "medium"
    grayscale: bool = False
    blur: Optional[int] = None
