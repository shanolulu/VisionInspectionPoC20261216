from dataclasses import dataclass
from typing import Literal, Protocol

from PIL import Image

from vision_inspection.config import InspectionConfig
from vision_inspection.roi import ROI


@dataclass(frozen=True)
class InspectionResult:
    status: Literal["OK", "NG"]
    score: float
    rule_id: str
    metrics: dict[str, float]
    explanation: str


class Inspector(Protocol):
    def inspect(
        self,
        image: Image.Image,
        roi: ROI,
        config: InspectionConfig,
    ) -> InspectionResult:
        """Return a deterministic result using the shared inspection contract."""
