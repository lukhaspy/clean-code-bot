"""Invoice processing module.

Reads invoice data from JSON, applies tax rates by category,
classifies totals, and writes the results back to JSON.
"""

import json
import logging
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InvoiceCategory(Enum):
    """Tax categories with their corresponding tax rates."""

    A = 1.16
    B = 1.08
    C = 1.21


class SpendStatus(Enum):
    """Classification of an invoice total relative to the threshold."""

    HIGH = "high"
    NORMAL = "normal"


HIGH_SPEND_THRESHOLD = 100.0


@dataclass
class ProcessedInvoice:
    """Result of applying tax and classification to a single invoice."""

    name: str
    total: float
    status: SpendStatus

    def to_dict(self) -> dict:
        """Serialize to a plain dictionary for JSON output."""
        return {
            "name": self.name,
            "total": self.total,
            "status": self.status.value,
        }


def classify_total(total: float) -> SpendStatus:
    """Return HIGH if the total exceeds the threshold, otherwise NORMAL."""
    return SpendStatus.HIGH if total > HIGH_SPEND_THRESHOLD else SpendStatus.NORMAL


def process_invoice(invoice: dict) -> ProcessedInvoice:
    """Apply the tax rate for the invoice's category and classify the result.

    Args:
        invoice: A dict with keys 'name', 'type' (A/B/C), and 'val'.

    Returns:
        A ProcessedInvoice with the computed total and spend status.

    Raises:
        ValueError: If the invoice type is not a known category.
    """
    category_key = invoice["type"]
    try:
        tax_rate = InvoiceCategory[category_key].value
    except KeyError:
        raise ValueError(f"Unknown invoice category: '{category_key}'")

    total = invoice["val"] * tax_rate
    status = classify_total(total)
    return ProcessedInvoice(name=invoice["name"], total=total, status=status)


def process_invoices(invoices: list[dict]) -> list[ProcessedInvoice]:
    """Process a batch of invoices, applying tax rates and classification.

    Args:
        invoices: List of raw invoice dicts.

    Returns:
        List of ProcessedInvoice results.
    """
    return [process_invoice(inv) for inv in invoices]


def load_json(path: Path) -> list[dict]:
    """Load and parse a JSON file.

    Args:
        path: Path to the JSON file.

    Returns:
        Parsed JSON content as a list of dicts.
    """
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data: list[dict], path: Path) -> None:
    """Write data to a JSON file with readable formatting.

    Args:
        data: Serializable data to write.
        path: Destination file path.
    """
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main() -> None:
    """Load invoices, process them, save results, and log high-spend warnings."""
    input_path = Path("input.json")
    output_path = Path("output.json")

    invoices = load_json(input_path)
    results = process_invoices(invoices)

    save_json([r.to_dict() for r in results], output_path)
    logger.info("Processed %d invoices -> %s", len(results), output_path)

    for result in results:
        if result.status is SpendStatus.HIGH:
            logger.warning("High spend: %s = %.2f", result.name, result.total)


if __name__ == "__main__":
    main()
