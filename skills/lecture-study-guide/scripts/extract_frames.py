"""Keep one frame per distinct slide in a lecture video.

Usage: python extract_frames.py video.mp4 out_dir [seconds_between_samples] [threshold]
Requires: ffmpeg on PATH, Pillow
"""
import glob
import os
import shutil
import subprocess
import sys

try:
    from PIL import Image, ImageChops, ImageStat
except ImportError:
    sys.exit('Missing package. Run: pip install pillow')

SECONDS = 5       # slides rarely change faster than this
THRESHOLD = 50    # mean squared pixel difference, each pixel capped at 255


def difference(a, b):
    squared = ImageChops.difference(a, b).point(lambda v: v * v)   # 8-bit image, so Pillow caps at 255
    return ImageStat.Stat(squared).mean[0]


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    video, out = sys.argv[1], sys.argv[2]
    every = int(sys.argv[3]) if len(sys.argv) > 3 else SECONDS
    limit = float(sys.argv[4]) if len(sys.argv) > 4 else THRESHOLD
    if not os.path.exists(video):
        sys.exit(f'Video not found: {video}')
    if not shutil.which('ffmpeg'):
        sys.exit('ffmpeg is not on PATH. Install it, then run this again.')
    if glob.glob(f'{out}/slide_*.jpg'):
        sys.exit(f'{out} already has slides in it. Use a new folder so old and new slides do not mix.')
    raw = os.path.join(out, '_raw')
    os.makedirs(raw, exist_ok=True)
    try:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', f'fps=1/{every}', f'{raw}/%05d.jpg'], check=True)
        kept, last = [], None
        for i, frame in enumerate(sorted(glob.glob(f'{raw}/*.jpg'))):
            with Image.open(frame) as im:
                small = im.convert('L').resize((64, 36))
            if last is None or difference(small, last) > limit:
                name = f'{out}/slide_{len(kept) + 1:02d}.jpg'
                os.replace(frame, name)
                kept.append((name, i * every))
                last = small
    except subprocess.CalledProcessError:
        sys.exit('ffmpeg could not read the video. See its message above.')
    finally:
        shutil.rmtree(raw, ignore_errors=True)
    if not kept:
        sys.exit('No frames extracted. The video may be shorter than the sampling interval.')
    for name, t in kept:
        print(f'{name}  starts near {t // 60}:{t % 60:02d}')


if __name__ == '__main__':
    main()
