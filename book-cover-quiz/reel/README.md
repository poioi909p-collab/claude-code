# 북 퀴즈 릴스

- `book-quiz-recap.mp4`: **송년회 후기 릴스** (정답 공개). 세로 1080×1920, 30fps, 50.8초, 4라운드. 첫 프레임이 "표지만 보고 책 제목 맞히기" 훅, 글자는 인스타 UI(위 12%, 아래 24%, 오른쪽 버튼 줄)를 피해 배치. 라운드마다 힌트 → "멈추고 맞혀 보세요" 3-2-1 → 정답. 끝 화면 "몇 권 맞히셨나요? / 책 좋아하는 친구에게 보내서 대결해 보세요".
- `book-quiz-recap-cover.jpg`: 릴스 커버(첫 프레임)
- `book-quiz-reel.mp4`: 티저 (정답 없음), 28.5초.

소리는 없으니 인스타그램에서 음악을 붙여 주세요.

다시 만들기: `node render.js $PWD/reel-recap.html <프레임 폴더>` → `ffmpeg -framerate 30 -i <프레임 폴더>/f%04d.jpg -c:v libx264 -crf 20 -pix_fmt yuv420p book-quiz-recap.mp4`
