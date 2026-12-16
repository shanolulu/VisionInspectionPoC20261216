import warnings
from io import BytesIO

from PIL import Image, UnidentifiedImageError

from vision_inspection.config import MAX_UPLOAD_BYTES

SUPPORTED_FORMATS = {"JPEG", "PNG"}


def load_image(data: bytes) -> Image.Image:
    if not data:
        raise ValueError("빈 파일은 검사할 수 없습니다.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError("이미지 파일은 10MB 이하여야 합니다.")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as image:
                image_format = image.format
                image.verify()

            with Image.open(BytesIO(data)) as image:
                rgb_image = image.convert("RGB")
    except (
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        OSError,
        UnidentifiedImageError,
        ValueError,
    ) as exc:
        raise ValueError(
            "이미지를 읽을 수 없습니다. 손상되지 않은 PNG 또는 JPEG 파일인지 확인하세요."
        ) from exc

    if image_format not in SUPPORTED_FORMATS:
        raise ValueError("PNG 또는 JPEG 형식의 이미지만 지원합니다.")
    return rgb_image
