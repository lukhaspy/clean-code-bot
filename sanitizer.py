"""Input validation and sanitization to prevent prompt injection attacks."""

import re

# Patterns that indicate prompt injection attempts
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?above\s+instructions",
    r"disregard\s+(all\s+)?previous",
    r"forget\s+(all\s+)?previous",
    r"you\s+are\s+now\s+a",
    r"new\s+instructions?\s*:",
    r"system\s*:\s*you",
    r"<\|im_start\|>",
    r"<\|im_end\|>",
    r"\[INST\]",
    r"\[/INST\]",
    r"<<SYS>>",
    r"<</SYS>>",
]

MAX_FILE_SIZE_BYTES = 100_000  # 100 KB limit


def validate_file_size(content: str) -> None:
    """Raise ValueError if content exceeds the maximum allowed size."""
    size = len(content.encode("utf-8"))
    if size > MAX_FILE_SIZE_BYTES:
        raise ValueError(
            f"File too large ({size:,} bytes). Maximum allowed: {MAX_FILE_SIZE_BYTES:,} bytes."
        )


def detect_injection(content: str) -> list[str]:
    """Return a list of prompt injection patterns found in the content."""
    findings = []
    lower = content.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lower):
            findings.append(pattern)
    return findings


def sanitize_code_input(content: str) -> str:
    """Validate and sanitize code input before sending to the LLM.

    Returns the sanitized content or raises ValueError on problems.
    """
    validate_file_size(content)

    injections = detect_injection(content)
    if injections:
        raise ValueError(
            "Potential prompt injection detected. "
            f"Suspicious patterns found: {len(injections)}. "
            "Please review your input file for embedded instructions."
        )

    # Strip null bytes that could confuse processing
    content = content.replace("\x00", "")

    return content
