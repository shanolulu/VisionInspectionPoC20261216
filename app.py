from datetime import datetime
from hashlib import sha256

import streamlit as st
from PIL import Image, ImageDraw

from vision_inspection.config import (
    DEFAULT_INSPECTION_CONFIG,
    InspectionConfig,
    MAX_UPLOAD_MB,
    RelativeROI,
)
from vision_inspection.factory import get_inspector
from vision_inspection.image_io import load_image
from vision_inspection.roi import ROI, resolve_roi

st.set_page_config(page_title="비전검사 PoC", page_icon="🔎", layout="wide")

st.title("비전검사 PoC")
st.caption(
    "규칙 기반 데모입니다. 이 결과는 실제 제품 품질을 보증하거나 "
    "생산 판정을 대체하지 않습니다."
)
st.info(
    "ROI 평균 밝기가 설정한 임계값 이상이면 OK입니다. "
    "점수는 평균 밝기를 0~100으로 정규화한 값이며 모델 신뢰도가 아닙니다."
)

with st.sidebar:
    st.header("검사 설정")
    brightness_threshold = st.slider(
        "OK 판정 밝기 임계값",
        min_value=0,
        max_value=255,
        value=int(DEFAULT_INSPECTION_CONFIG.brightness_threshold),
        help="ROI 평균 밝기가 이 값 이상이면 OK로 판정합니다.",
    )
    roi_width_percent = st.slider(
        "ROI 가로 크기 (%)",
        min_value=10,
        max_value=100,
        value=int(DEFAULT_INSPECTION_CONFIG.roi.width * 100),
        help="ROI는 이미지 중앙에 유지되며 가로 크기만 조절합니다.",
    )
    roi_height_percent = st.slider(
        "ROI 세로 크기 (%)",
        min_value=10,
        max_value=100,
        value=int(DEFAULT_INSPECTION_CONFIG.roi.height * 100),
        help="ROI는 이미지 중앙에 유지되며 세로 크기만 조절합니다.",
    )

inspection_config = InspectionConfig(
    brightness_threshold=float(brightness_threshold),
    roi=RelativeROI(
        x=(1 - roi_width_percent / 100) / 2,
        y=(1 - roi_height_percent / 100) / 2,
        width=roi_width_percent / 100,
        height=roi_height_percent / 100,
    ),
)
settings_key = (
    brightness_threshold,
    roi_width_percent,
    roi_height_percent,
)

uploaded_files = st.file_uploader(
    "검사 이미지 선택 (PNG/JPEG, 파일당 최대 10MB)",
    type=["png", "jpg", "jpeg"],
    max_upload_size=MAX_UPLOAD_MB,
    accept_multiple_files=True,
)

if "inspection_results" not in st.session_state:
    st.session_state.inspection_results = []
if "latest_inspection" not in st.session_state:
    st.session_state.latest_inspection = None

image: Image.Image | None = None
image_hash = ""
roi: ROI | None = None

if not uploaded_files:
    st.write("이미지를 업로드하면 설정한 검사 영역과 원본을 확인할 수 있습니다.")
else:
    image_records = []
    for uploaded_file in uploaded_files:
        image_data = uploaded_file.getvalue()
        image_records.append(
            {
                "file": uploaded_file,
                "data": image_data,
                "hash": sha256(image_data).hexdigest(),
            }
        )
    selection_token = sha256(
        "".join(record["hash"] for record in image_records).encode()
    ).hexdigest()[:16]
    selected_index = st.selectbox(
        "검사할 이미지 선택",
        options=range(len(image_records)),
        format_func=lambda index: (
            f"{index + 1}. {image_records[index]['file'].name}"
        ),
        key=f"selected_image_{selection_token}",
    )
    selected_record = image_records[selected_index]
    uploaded_file = selected_record["file"]
    image_hash = selected_record["hash"]
    try:
        image = load_image(selected_record["data"])
        roi = resolve_roi(image.width, image.height, inspection_config.roi)
    except ValueError as exc:
        st.error(str(exc))
        image = None
        roi = None

if image is not None and roi is not None:
    marked_image = image.copy()
    draw = ImageDraw.Draw(marked_image)
    draw.rectangle(
        (roi.left, roi.top, roi.right - 1, roi.bottom - 1),
        outline=(255, 0, 0),
        width=max(2, min(image.size) // 200),
    )
    original_column, roi_column = st.columns(2)
    with original_column:
        st.subheader("원본 이미지와 ROI")
        st.image(marked_image, width="stretch")
    with roi_column:
        st.subheader("검사 영역 (ROI)")
        st.image(image.crop((roi.left, roi.top, roi.right, roi.bottom)), width="stretch")

    st.caption(
        f"파일: {uploaded_file.name} · 이미지 크기: {image.width} × {image.height} px · "
        f"ROI: ({roi.left}, {roi.top}) - ({roi.right}, {roi.bottom})"
    )

    if st.button("검사 실행", type="primary"):
        try:
            result = get_inspector().inspect(
                image,
                roi,
                inspection_config,
            )
        except ValueError as exc:
            st.error(f"검사를 완료하지 못했습니다: {exc}")
        else:
            inspection = {
                "검사 시각": datetime.now().astimezone().isoformat(timespec="seconds"),
                "파일명": uploaded_file.name,
                "판정": result.status,
                "점수": result.score,
                "ROI 평균 밝기": result.metrics["mean_brightness"],
                "밝기 임계값": brightness_threshold,
                "ROI 가로 (%)": roi_width_percent,
                "ROI 세로 (%)": roi_height_percent,
                "규칙": result.rule_id,
                "설명": result.explanation,
                "image_hash": image_hash,
                "settings_key": settings_key,
            }
            st.session_state.inspection_results.insert(0, inspection)
            st.session_state.latest_inspection = inspection

    latest = st.session_state.latest_inspection
    if (
        latest is not None
        and latest["image_hash"] == image_hash
        and latest["settings_key"] == settings_key
    ):
        st.subheader("검사 결과")
        result_column, score_column, brightness_column = st.columns(3)
        result_column.metric("판정", latest["판정"])
        score_column.metric("정규화 밝기 점수", f"{latest['점수']:.2f} / 100")
        brightness_column.metric("ROI 평균 밝기", f"{latest['ROI 평균 밝기']:.2f} / 255")
        st.write(latest["설명"])

st.subheader("세션 검사 이력")
if st.session_state.inspection_results:
    table_rows = [
        {
            key: value
            for key, value in item.items()
            if key not in {"image_hash", "settings_key"}
        }
        for item in st.session_state.inspection_results
    ]
    st.dataframe(table_rows, hide_index=True, width="stretch")
else:
    st.write("아직 검사 결과가 없습니다.")
