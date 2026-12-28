"""Offline provider: serves the canned fixtures for bundled sample images."""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path

from .mock_fixtures import FIXTURES, SAMPLE_FILES


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class MockProvider:
    """Selects a fixture by matching the uploaded image's SHA-256 against samples/."""

    def __init__(self, samples_dir: Path | None = None):
        self._hash_to_key: dict[str, str] = {}
        if samples_dir is not None and samples_dir.is_dir():
            for key, filename in SAMPLE_FILES.items():
                path = samples_dir / filename
                if path.is_file():
                    self._hash_to_key[sha256_hex(path.read_bytes())] = key

    def key_for(self, image_bytes: bytes) -> str:
        return self._hash_to_key.get(sha256_hex(image_bytes), "generic")

    def extract(self, image_bytes: bytes, language: str = "en") -> dict:
        fixture = FIXTURES[self.key_for(image_bytes)]
        result = copy.deepcopy(fixture["extract_base"])
        text = fixture["text"].get(language) or fixture["text"]["en"]
        result.update(copy.deepcopy(text))
        return result

    def verify(self, image_bytes: bytes, language: str = "en") -> dict:
        fixture = FIXTURES[self.key_for(image_bytes)]
        verify = copy.deepcopy(fixture["verify"])
        notes = verify.get("notes", {})
        verify["notes"] = notes.get(language) or notes.get("en") or []
        return verify
