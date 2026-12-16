import math
from dataclasses import dataclass

from PIL import Image

from vision_inspection.config import RelativeROI


@dataclass(frozen=True)
class ROI:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        return self.right - self.left

    @property
    def height(self) -> int:
        return self.bottom - self.top


def resolve_roi(image_width: int, image_height: int, relative_roi: RelativeROI) -> ROI:
    values = (
        relative_roi.x,
        relative_roi.y,
        relative_roi.width,
        relative_roi.height,
    )
    if not all(math.isfinite(value) for value in values):
        raise ValueError("ROI 좌표는 유한한 숫자여야 합니다.")
    if image_width <= 0 or image_height <= 0:
        raise ValueError("이미지 크기는 0보다 커야 합니다.")
    if (
        relative_roi.x < 0
        or relative_roi.y < 0
        or relative_roi.width <= 0
        or relative_roi.height <= 0
        or relative_roi.x + relative_roi.width > 1
        or relative_roi.y + relative_roi.height > 1
    ):
        raise ValueError("ROI는 이미지 범위 안의 양수 크기 영역이어야 합니다.")

    roi = ROI(
        left=math.floor(relative_roi.x * image_width),
        top=math.floor(relative_roi.y * image_height),
        right=math.ceil((relative_roi.x + relative_roi.width) * image_width),
        bottom=math.ceil((relative_roi.y + relative_roi.height) * image_height),
    )
    if roi.width <= 0 or roi.height <= 0:
        raise ValueError("ROI가 비어 있습니다. 이미지 크기와 ROI 설정을 확인하세요.")
    return roi


def crop_roi(image: Image.Image, roi: ROI) -> Image.Image:
    if (
        roi.left < 0
        or roi.top < 0
        or roi.right > image.width
        or roi.bottom > image.height
        or roi.width <= 0
        or roi.height <= 0
    ):
        raise ValueError("ROI가 이미지 범위를 벗어났거나 비어 있습니다.")
    return image.crop((roi.left, roi.top, roi.right, roi.bottom))
