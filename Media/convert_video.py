"""Convert a local video to a Cardputer-friendly MJPEG/MP3 MP4."""
import argparse
from pathlib import Path
import shutil
import subprocess


def ffmpeg():
    if path := shutil.which("ffmpeg"):
        return path
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def convert(src, dest, start=0, duration=None):
    dest = Path(dest)
    if dest.exists():
        raise FileExistsError(dest)
    args = [ffmpeg(), "-nostdin", "-loglevel", "error", "-n", "-ss", str(start), "-i", src]
    if duration is not None:
        args += ["-t", str(duration)]
    subprocess.run(args + [
        "-map", "0:v:0", "-map", "0:a:0?", "-map_metadata", "-1", "-map_chapters", "-1",
        "-vf", "fps=10,transpose=clock:passthrough=landscape,scale=240:134:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=area,setsar=1",
        "-c:v", "mjpeg", "-pix_fmt", "yuvj420p", "-q:v", "6", "-huffman", "default",
        "-c:a", "libmp3lame", "-ar", "22050", "-ac", "1", "-b:a", "48k",
        "-movflags", "+faststart", dest], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="e.g. CLIP.MP4")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".mp4":
        parser.error("Use an MP4 output filename")
    convert(args.input, args.output)
