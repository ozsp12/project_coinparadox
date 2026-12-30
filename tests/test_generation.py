"""End-to-end smoke tests for the artifact generator."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image

from coinparadox.generate import FIGURE_NAMES, VIDEO_NAMES, GIF_NAMES, generate_assets


class GenerationTests(unittest.TestCase):
    def test_all_figures(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = generate_assets(root, dpi=45, figures_only=True)
            self.assertEqual(set(paths), {root/"figures"/name for name in FIGURE_NAMES})
            for path in paths:
                with Image.open(path) as image:
                    image.verify()
                with Image.open(path) as image:
                    self.assertGreater(min(image.size), 40)

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg not installed")
    def test_all_videos_decode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = generate_assets(root,dpi=45,frames=8,fps=4,video_dpi=40)
            self.assertEqual(len(paths),len(FIGURE_NAMES)+len(VIDEO_NAMES)+len(GIF_NAMES))
            for name in GIF_NAMES:
                with Image.open(root/"animations"/name) as gif:
                    self.assertEqual(gif.format,"GIF")
                    self.assertGreater(gif.n_frames,1)
                    for frame in range(gif.n_frames):
                        gif.seek(frame)
                        gif.load()
            for name in VIDEO_NAMES:
                path = root/"animations"/name
                self.assertGreater(path.stat().st_size,1000)
                subprocess.run(["ffmpeg","-v","error","-i",str(path),"-f","null","-"],
                               check=True,capture_output=True)


if __name__ == "__main__":
    unittest.main()
