from typing import Optional


VALID_SIZES = (
    "small",
    "medium",
    "large",
)

MIN_BLUR = 0
MAX_BLUR = 10

VALID_BOOLEAN_VALUES = {
    "true",
    "false",
}


def validate_size(
    size: str,
) -> str:
    """
    Validate image size.
    """

    if size not in VALID_SIZES:
        raise ValueError(
            "Unsupported image size. "
            f"Allowed values: {', '.join(sorted(VALID_SIZES))}"
        )

    return size



def validate_blur(
    blur: Optional[int],
) -> Optional[int]:
    """
    Validate blur intensity.
    """

    if blur in (None, ""):
        return None


    try:
        blur = int(blur)

    except (TypeError, ValueError):

        raise ValueError(
            "Blur must be an integer"
        )


    if blur < MIN_BLUR or blur > MAX_BLUR:

        raise ValueError(
            "Blur must be between "
            f"{MIN_BLUR} and {MAX_BLUR}"
        )


    return blur



def validate_grayscale(
    value: Optional[str],
) -> bool:

    if value is None:
        return False


    if value not in VALID_BOOLEAN_VALUES:
        raise ValueError(
            "Grayscale must be true or false"
        )


    return value == "true"
