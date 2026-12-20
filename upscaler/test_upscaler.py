"""자체 점검: python -m unittest test_upscaler (리눅스·맥; 진짜 AI 엔진 대신 Pillow로 키우는 가짜 엔진 사용)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

import upscaler as u

FAKE_ENGINE = f"""#!{sys.executable}
import sys
from pathlib import Path
from PIL import Image
a = dict(zip(sys.argv[1::2], sys.argv[2::2]))
src, dst, s = Path(a["-i"]), Path(a["-o"]), int(a["-s"])
pairs = [(f, dst / (f.stem + ".png")) for f in sorted(src.iterdir())] if src.is_dir() else [(src, dst)]
for i, o in pairs:
    im = Image.open(i)
    im.resize((im.width * s, im.height * s)).save(o)
"""


class Logic(unittest.TestCase):
    def test_pick_scale(self):
        self.assertEqual(u.pick_scale((800, 600), 2, None), 2)
        self.assertEqual(u.pick_scale((1920, 1080), None, 3840), 2)
        self.assertEqual(u.pick_scale((1000, 500), None, 3840), 4)
        self.assertEqual(u.pick_scale((500, 500), None, 3840), 4)  # 4배로도 부족하면 4배 후 늘린다
        self.assertEqual(u.pick_scale((3000, 2000), None, 1080), 2)  # 이미 크면 2배로 선명하게 한 뒤 줄인다

    def test_final_size(self):
        self.assertEqual(u.final_size((800, 600), 2, None), (1600, 1200))
        self.assertEqual(u.final_size((1000, 500), 4, 3840), (3840, 1920))
        self.assertEqual(u.final_size((500, 1000), 2, 1080), (540, 1080))

    def test_model_for(self):
        self.assertEqual(u.model_for(3, False, False), ("realesr-animevideov3-x3", 3))
        self.assertEqual(u.model_for(2, True, False), ("realesrgan-x4plus", 4))
        self.assertEqual(u.model_for(2, True, True), ("realesrgan-x4plus-anime", 4))


@unittest.skipIf(os.name == "nt" or not shutil.which("ffmpeg"), "리눅스·맥에서 ffmpeg가 있을 때만")
class Pipeline(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        engine = self.tmp / "fake-engine"
        engine.write_text(FAKE_ENGINE)
        engine.chmod(0o755)
        self.old = u.ENGINE, u.FFMPEG, u.FFPROBE
        u.ENGINE, u.FFMPEG, u.FFPROBE = engine, shutil.which("ffmpeg"), shutil.which("ffprobe")

    def tearDown(self):
        u.ENGINE, u.FFMPEG, u.FFPROBE = self.old
        shutil.rmtree(self.tmp)

    def test_image_korean_name_and_target(self):
        src = self.tmp / "옛날 사진 (1).jpg"
        Image.new("RGB", (300, 200), "red").save(src)
        out = u.process_image(src, self.tmp, None, 1080, False, False)
        self.assertEqual(out.name, "옛날 사진 (1)_업스케일.jpg")
        self.assertEqual(Image.open(out).size, (1080, 720))

    def test_png_fixed_scale(self):
        src = self.tmp / "a.png"
        Image.new("RGBA", (50, 40)).save(src)
        self.assertEqual(Image.open(u.process_image(src, self.tmp, 2, None, True, False)).size, (100, 80))

    def test_video_keeps_audio(self):
        src = self.tmp / "클립.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=10:duration=1",
                        "-f", "lavfi", "-i", "sine=duration=1", "-shortest", "-pix_fmt", "yuv420p", str(src)], check=True)
        ticks = []
        out = u.process_video(src, self.tmp, 2, None, False, False, lambda d, t: ticks.append(t))
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,nb_frames",
                                "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout
        self.assertIn("video,320,180,10", probe)
        self.assertIn("audio", probe)

    def test_collect_filters(self):
        for n in ("a.jpg", "b.MP4", "c.txt"):
            (self.tmp / n).write_bytes(b"")
        self.assertEqual([f.name for f in u.collect([self.tmp])], ["a.jpg", "b.MP4"])


if __name__ == "__main__":
    unittest.main()
