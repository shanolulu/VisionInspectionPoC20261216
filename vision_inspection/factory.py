from vision_inspection.brightness import BrightnessInspector
from vision_inspection.contracts import Inspector


def get_inspector() -> Inspector:
    return BrightnessInspector()
