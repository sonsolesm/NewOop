"""Photo classification service.

This module is intentionally isolated behind a single function,
`classify_photo`, so the mock implementation below can later be swapped
for a real call to a vision-capable model (e.g. an LLM vision API) without
touching any other part of the codebase -- only this file would change.

Current implementation: a deterministic mock. It derives a category and
condition from a hash of the uploaded file's content, so the same photo
always yields the same result (useful for demos and tests) without ever
calling an external service.
"""

import hashlib
from dataclasses import dataclass

from .models import Category, Condition


@dataclass(frozen=True)
class ClassificationResult:
    category: str
    condition: str
    confidence: float


_CATEGORIES = [Category.CLOTHING, Category.ELECTRONICS, Category.FURNITURE, Category.OTHER]
_CONDITIONS = [Condition.GOOD, Condition.FAIR, Condition.POOR]


def classify_photo(photo_file) -> ClassificationResult:
    """Return a (mock) category, condition and confidence score for a photo.

    Args:
        photo_file: a Django file-like object (e.g. an ImageField file).

    Returns:
        ClassificationResult with a category, a condition and a confidence
        score in [0, 1]. This mock never fails and always returns a result;
        a real implementation should handle API errors and low-confidence
        cases explicitly.
    """
    photo_file.seek(0)
    digest = hashlib.sha256(photo_file.read()).hexdigest()
    photo_file.seek(0)

    category = _CATEGORIES[int(digest[:8], 16) % len(_CATEGORIES)]
    condition = _CONDITIONS[int(digest[8:16], 16) % len(_CONDITIONS)]
    # Mock confidence in a realistic-looking range rather than a fixed value.
    confidence = 0.75 + (int(digest[16:18], 16) / 255) * 0.24

    return ClassificationResult(category=category, condition=condition, confidence=round(confidence, 2))
