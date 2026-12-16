from dataclasses import dataclass


MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_UPLOAD_MB = MAX_UPLOAD_BYTES // (1024 * 1024)


@dataclass(frozen=True)
class RelativeROI:
    x: float = 0.25
    y: float = 0.25
    width: float = 0.5
    height: float = 0.5


@dataclass(frozen=True)
class InspectionConfig:
    brightness_threshold: float = 128.0
    roi: RelativeROI = RelativeROI()


DEFAULT_INSPECTION_CONFIG = InspectionConfig()
