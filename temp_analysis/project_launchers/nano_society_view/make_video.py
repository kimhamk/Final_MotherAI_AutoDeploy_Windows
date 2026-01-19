
#!/usr/bin/env python3
import os
import subprocess
import argparse

def make_video(frames_dir, output, fps=1):
    # expects frames named in order like frame_0_*.png etc.
    pattern = os.path.join(frames_dir, "frame_%d_*.png")
    # Use ffmpeg to make time-lapse video
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate", str(fps),
        "-pattern_type", "glob",
        "-i", os.path.join(frames_dir, "frame_*_*.png"),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        output
    ]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Compose nano-society frames into video.")
    parser.add_argument('--frames', default='nano_society_view/frames', help='Directory with frame PNGs')
    parser.add_argument('--out', default='nano_society_evolution.mp4', help='Output video file')
    parser.add_argument('--fps', type=int, default=1, help='Frames per second (time compression)')
    args = parser.parse_args()
    make_video(args.frames, args.out, fps=args.fps)
