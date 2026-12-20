# 가벼운 업스케일러 (v0.1)

사진·영상 화질을 올리는 윈도우 프로그램이에요. 모든 처리는 PC 안에서 하고, 인터넷을 쓰지 않아요.

- **빠른 모드(기본)**: 가벼운 AI 모델(`realesr-animevideov3`)로 필요한 배율(2~4배)만큼만 키워요.
- **최고화질 모드**: 무거운 모델(`realesrgan-x4plus`)로 4배 키운 뒤 목표 크기로 맞춰요.
- **목적별 버튼**: 2배, 4배(인쇄용), 배경화면 4K, SNS용(긴 변 1080px), 그림·애니 4배
- 결과는 원본 옆 `업스케일 결과` 폴더에 저장돼요. 영상은 소리도 그대로 유지해요.

## 윈도우에서 exe 만들기

1. [Python](https://www.python.org/downloads/)을 설치해요. 설치할 때 **Add python.exe to PATH**를 체크하세요.
2. 이 `upscaler` 폴더를 윈도우 PC에 복사해요.
3. `build.bat`를 더블클릭해요. AI 엔진과 ffmpeg를 내려받고 프로그램을 묶어요.
4. `dist\LiteUpscaler` 폴더가 완성본이에요. 이 폴더를 통째로 zip으로 묶어서 배포하면 돼요.

## 사용자 PC 조건

- Windows 10/11, 64비트
- Vulkan을 지원하는 그래픽 드라이버 (2016년 이후 인텔 내장·AMD·NVIDIA 그래픽 대부분)

## 자체 점검 (개발용, 리눅스·맥)

```bash
python -m unittest test_upscaler
```

진짜 AI 엔진 대신 Pillow로 키우는 가짜 엔진으로 사진·한글 파일명·영상(소리 포함) 흐름을 점검해요.
