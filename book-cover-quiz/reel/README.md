# 북 퀴즈 릴스 (티저)

`book-quiz-reel.mp4`: 세로 1080×1920, 30fps, 28.5초. 정답은 공개하지 않는 티저입니다. 소리는 없으니 인스타그램에서 음악을 붙여 주세요.

다시 만들기: `node render.js $PWD/reel.html <프레임 폴더>` → `ffmpeg -framerate 30 -i <프레임 폴더>/f%04d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p book-quiz-reel.mp4`
