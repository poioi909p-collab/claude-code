# 북 퀴즈 릴스

- `book-quiz-recap.mp4`: **송년회 후기 릴스** (정답 공개). 세로 1080×1920, 30fps, 54.6초, 4라운드. 시작은 송년회장 사진(스크린에 게임 첫 화면 합성, `venue.jpg`)에서 스크린 안으로 다가가며 "표지만 보고 책 제목 맞히기". 글자는 인스타 UI(위 12%, 아래 24%, 오른쪽 버튼 줄)를 피해 배치. 라운드마다 힌트 → "멈추고 맞혀 보세요" 3-2-1 → 정답. "몇 권 맞히셨나요?" 다음 마지막은 단체 사진을 손그림으로 바꾼 "함께해서 즐거웠어요".
- `book-quiz-recap-cover.jpg`: 릴스 커버(첫 프레임)
- `book-quiz-reel.mp4`: 티저 (정답 없음), 28.5초.

소리는 없으니 인스타그램에서 음악을 붙여 주세요.

다시 만들기: `node render.js $PWD/reel-recap.html <프레임 폴더>` → `ffmpeg -framerate 30 -i <프레임 폴더>/f%04d.jpg -c:v libx264 -crf 20 -pix_fmt yuv420p book-quiz-recap.mp4`
