# 북 퀴즈 릴스

- `book-quiz-recap.mp4`: **송년회 후기용** (정답 공개). 세로 1080×1920, 30fps, 42.3초. 3라운드(무서운 게 딱! 좋아! · 지구 끝의 온실 · 물고기는 존재하지 않는다). 첫 화면 "송년회에서 했던 게임을 소개합니다 · 여러분도 맞혀 보세요!". 라운드마다 힌트 → "멈추고 맞혀 보세요" 3-2-1 카운트다운 → 정답. 끝 화면 "몇 권 맞히셨나요?"
- `book-quiz-reel.mp4`: 티저 (정답 없음), 28.5초.

소리는 없으니 인스타그램에서 음악을 붙여 주세요.

다시 만들기: `node render.js $PWD/reel-recap.html <프레임 폴더>` → `ffmpeg -framerate 30 -i <프레임 폴더>/f%04d.jpg -c:v libx264 -crf 20 -pix_fmt yuv420p book-quiz-recap.mp4`
