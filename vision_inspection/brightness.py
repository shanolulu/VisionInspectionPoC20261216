import math

from PIL import Image, ImageStat

from vision_inspection.config import InspectionConfig
from vision_inspection.contracts import InspectionResult
from vision_inspection.roi import ROI, crop_roi


class BrightnessInspector:
    rule_id = "mean_brightness_threshold"

    def inspect(
        self,
        image: Image.Image,
        roi: ROI,
        config: InspectionConfig,
    ) -> InspectionResult:
        if (
            not math.isfinite(config.brightness_threshold)
            or not 0 <= config.brightness_threshold <= 255
        ):
            raise ValueError("밝기 임계값은 0~255 범위의 유한한 숫자여야 합니다.")

        roi_image = crop_roi(image, roi)
        mean_brightness = ImageStat.Stat(roi_image.convert("L")).mean[0]
        score = round(mean_brightness / 255 * 100, 2)
        status = "OK" if mean_brightness >= config.brightness_threshold else "NG"

        return InspectionResult(
            status=status,
            score=score,
            rule_id=self.rule_id,
            metrics={"mean_brightness": round(mean_brightness, 2)},
            explanation=(
                f"ROI 평균 밝기 {mean_brightness:.2f}가 "
                f"임계값 {config.brightness_threshold:.2f} "
                f"{'이상' if status == 'OK' else '미만'}입니다."
            ),
        )
