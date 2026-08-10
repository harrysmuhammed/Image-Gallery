from typing import Dict


IMAGE_SIZES = {
    "small": {
        "width": 300,
        "height": 300,
    },
    "medium": {
        "width": 600,
        "height": 600,
    },
    "large": {
        "width": 1200,
        "height": 1200,
    },
}


def get_dimensions(size: str) -> Dict[str, int]:
    """
    Convert a named size into image dimensions.
    """

    return IMAGE_SIZES[size]
