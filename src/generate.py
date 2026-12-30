"""Generate all versioned visual assets with a single CLI command."""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.animation import FFMpegWriter, PillowWriter

from . import render

FIGURE_NAMES = tuple(f"fig{i}.png" for i in range(1, 11))
VIDEO_NAMES = ("epicycloid.mp4", "hypocycloid.mp4", "aristotle_wheel.mp4")
GIF_NAMES = ("epicycloid.gif", "hypocycloid.gif")


def generate_assets(output: Path | str = "assets", *, dpi: int = 300,
                    frames: int = 144, fps: int = 24, video_dpi: int = 120,
                    figures_only: bool = False) -> list[Path]:
    """Generate ten PNG figures and, unless disabled, three MP4s and two cover GIFs."""
    if min(dpi, fps, video_dpi) < 1 or frames < 2:
        raise ValueError("Positive resolutions and FPS, and at least two frames, are required.")
    if not figures_only and not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg is required for video export; install it or use --figures-only.")
    output = Path(output)
    figures = output / "figures"
    videos = output / "animations"
    figures.mkdir(parents=True, exist_ok=True)
    jobs = (
        lambda: render.draw_equal_quincunx_with_arrows(),
        lambda: render.draw_rolling_diagram(),
        lambda: render.plot_roulette(),
        lambda: render.plot_coordinate_diagram(),
        lambda: render.plot_roulette_panel([1,2,3,4,2.5,5.8,25,100]),
        lambda: render.plot_coin_orientations(),
        lambda: render.plot_roulette(internal=True),
        lambda: render.plot_roulette_panel([3,4,5,6,2.1,3.8,5.5,100],internal=True),
        lambda: render.plot_aristotle_wheel(R=2,r=1),
        lambda: render.plot_aristotle_wheel(R=2,r=.2),
    )
    paths = []
    for name, render_figure in zip(FIGURE_NAMES, jobs, strict=True):
        fig = render_figure()
        path = figures / name
        try:
            fig.savefig(path,dpi=dpi,bbox_inches="tight",facecolor="white")
        finally:
            plt.close(fig)
        paths.append(path)
    if not figures_only:
        videos.mkdir(parents=True, exist_ok=True)
        animations = (
            lambda: render.animate_roulette(frames=frames,interval=1000/fps),
            lambda: render.animate_roulette(internal=True,frames=frames,interval=1000/fps),
            lambda: render.animate_aristotle_wheel(R=4,r=1,frames=frames,interval=1000/fps),
        )
        for name, make_animation in zip(VIDEO_NAMES,animations,strict=True):
            animation = make_animation()
            path = videos / name
            try:
                writer = FFMpegWriter(fps=fps,codec="h264",
                    extra_args=["-pix_fmt","yuv420p","-movflags","+faststart","-crf","22"])
                animation.save(path,writer=writer,dpi=video_dpi)
            finally:
                plt.close(animation._fig)
            paths.append(path)
        for name, internal in zip(GIF_NAMES, (False, True), strict=True):
            cover = render.animate_roulette(internal=internal, frames=64, interval=1000/16)
            gif = videos / name
            try:
                cover.save(gif, writer=PillowWriter(fps=16), dpi=60)
            finally:
                plt.close(cover._fig)
            paths.append(gif)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path("assets"),help="Output directory (default: assets)")
    parser.add_argument("--dpi",type=int,default=300,help="PNG resolution")
    parser.add_argument("--frames",type=int,default=144,help="Frames per video")
    parser.add_argument("--fps",type=int,default=24,help="Video frame rate")
    parser.add_argument("--video-dpi",type=int,default=120,help="Video render resolution")
    parser.add_argument("--figures-only",action="store_true",help="Skip MP4 and GIF encoding")
    args = parser.parse_args()
    for path in generate_assets(args.output,dpi=args.dpi,frames=args.frames,
                                fps=args.fps,video_dpi=args.video_dpi,figures_only=args.figures_only):
        print(path)


if __name__ == "__main__":
    main()
