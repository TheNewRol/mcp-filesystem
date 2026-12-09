"""Numeric clamps for offsets, lengths and other bounded inputs."""
from __future__ import annotations


def clamp(value: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, value))


def clamp_offset(offset: int) -> int:
    return max(0, int(offset))


def clamp_length(length: int, max_bytes: int) -> int:
    return clamp(int(length), 0, max_bytes)
