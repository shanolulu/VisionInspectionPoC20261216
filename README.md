# 비전검사 PoC 웹앱

검사 이미지를 업로드해 중앙 관심 영역(ROI)의 평균 밝기를 계산하고, 간단한 OK/NG 결과를 확인하는 Streamlit 데모입니다. 머신러닝 모델을 사용하지 않으며 실제 생산 품질 판정에 사용할 수 없습니다.

## 필요한 환경

- Windows 11
- Python 3.13 이상
- VS Code (선택)

## 설치 및 실행 (PowerShell)

프로젝트 폴더에서 아래 명령을 실행합니다.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

브라우저가 자동으로 열리지 않으면 터미널에 표시되는 로컬 주소를 브라우저에서 엽니다. 종료하려면 터미널에서 `Ctrl+C`를 누릅니다.

같은 프로젝트를 다시 실행할 때는 가상 환경 생성 명령을 생략하고 설치/실행 명령을 사용합니다. Python 3.13이 설치되어 있지 않다면 Python 3.13 이상의 설치 버전에 맞춰 첫 명령의 `-3.13`을 변경합니다.

## 사용 방법

1. PNG 또는 JPEG 이미지를 여러 장 업로드합니다(파일당 최대 10MB).
2. 목록에서 검사할 이미지 한 장을 선택합니다.
3. 왼쪽 **검사 설정**에서 밝기 임계값과 ROI 가로/세로 크기를 조정합니다.
4. 빨간 사각형으로 표시된 중앙 ROI와 원본을 확인합니다.
5. **검사 실행**을 눌러 선택한 이미지의 결과를 봅니다.
6. 다른 이미지를 선택해 같은 설정 또는 새 설정으로 검사할 수 있으며, 검사 이력은 현재 앱 세션에서 확인할 수 있습니다.

기본 ROI는 이미지의 중앙 50% × 50%이며 가로/세로 각각 10~100%로 조정할 수 있습니다. 기본 밝기 임계값은 128이며 0~255로 조정할 수 있습니다. ROI 평균 밝기가 설정한 임계값 이상이면 OK, 미만이면 NG입니다. 정규화 밝기 점수는 `평균 밝기 ÷ 255 × 100`이며 판정 임계값과 별개이고 검사 품질이나 모델 신뢰도를 뜻하지 않습니다. 이 값과 기준은 데모 목적으로만 사용합니다. 검사 이력에는 각 검사에 사용된 설정도 함께 표시됩니다.

## 테스트

가상 환경에서 실행합니다.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

## 프로젝트 구조

- `app.py`: Streamlit 화면과 세션 결과 표시
- `vision_inspection/image_io.py`: 업로드 이미지 검증 및 메모리 로딩
- `vision_inspection/roi.py`: ROI 좌표 계산과 추출
- `vision_inspection/contracts.py`: 판정기 공통 인터페이스와 결과 형식
- `vision_inspection/brightness.py`: 기본 평균 밝기 판정 규칙
- `vision_inspection/factory.py`: 기본 판정기 선택 지점
- `tests/`: ROI, 판정 경계, 점수 범위, 이미지 입력 단위 테스트

새 판정기는 `Inspector` 계약과 `InspectionResult` 형식을 구현하고 `factory.py`에서 선택하도록 연결합니다. UI는 판정 알고리즘의 내부 계산에 직접 의존하지 않습니다.

## 한계

조명, 노출, 제품 위치 및 이미지 품질 변화에 영향을 받으며 실제 결함 검출 성능을 보장하지 않습니다. 생산 적용 전 대표 이미지 기반 검증과 품질 기준 승인이 필요합니다.
