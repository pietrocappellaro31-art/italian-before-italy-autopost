"""Bring a finished Reel's audio to -14 LUFS integrated with true peak at most -1 dBTP (video stream copied).
A gentle limiter first (oversampled), dynamic loudnorm, then an exact gain trim measured on the result.
python3 fix_loud.py IN.mp4 OUT.mp4"""
import json
import subprocess
import sys


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    return float(js["input_i"]), float(js["input_tp"])


def run(src, dst, chain):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-map", "0:v", "-map", "0:a", "-c:v", "copy",
                    "-af", chain, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart",
                    dst], check=True)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    tmp = dst + ".tmp.mp4"
    run(src, tmp, "aresample=192000,volume=4dB,alimiter=limit=0.6:attack=2:release=60:level=false,aresample=48000,"
                  "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000")
    i, tp = measure(tmp)
    run(tmp, dst, f"volume={-14 - i:.2f}dB")
    i, tp = measure(dst)
    import os
    os.remove(tmp)
    print(json.dumps({"lufs": i, "true_peak": tp}))
    if abs(i + 14) > 0.5 or tp > -1.0:
        raise SystemExit("loudness out of range")


if __name__ == "__main__":
    main()
