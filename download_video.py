#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Video Downloader
用法:
    python download_video.py [视频URL]
    python download_video.py                    # 下载默认视频
    python download_video.py https://...        # 下载指定视频

依赖:
    - cookies.txt 放在脚本同目录（用于绕过 YouTube 验证）
"""

import os
import sys
import subprocess
import shutil
import urllib.request
import zipfile
import argparse

# ============ 配置（相对脚本所在目录，不依赖当前工作目录）============
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "youtube_downloads")
COOKIES_FILE = os.path.join(SCRIPT_DIR, "cookies.txt")
FFMPEG_DIR = os.path.join(SCRIPT_DIR, "ffmpeg_temp")

DEFAULT_URL = "https://www.youtube.com/watch?v=99gdD_Y7tZA"


def run(cmd, **kwargs):
    """运行命令并返回返回码"""
    print(f"  $ {' '.join(cmd) if isinstance(cmd, list) else cmd}")
    result = subprocess.run(cmd, shell=isinstance(cmd, str), **kwargs)
    return result.returncode


def get_home_dir():
    """跨平台获取用户主目录"""
    return os.environ.get("HOME") or os.environ.get("USERPROFILE") or os.path.expanduser("~")


def check_deno():
    """检查 Deno，没有则自动安装"""
    print("[1/5] Checking Deno...")
    if shutil.which("deno"):
        print("      Deno OK")
        return True

    print("      Installing Deno...")
    deno_dir = os.path.join(get_home_dir(), ".deno", "bin")
    os.makedirs(deno_dir, exist_ok=True)

    try:
        # 自动获取最新版本
        print("      Fetching latest Deno version...")
        import urllib.request
        req = urllib.request.Request(
            "https://api.github.com/repos/denoland/deno/releases/latest",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            import json
            data = json.loads(resp.read().decode())
            version = data["tag_name"]  # e.g. "v2.2.12"

        zip_url = f"https://github.com/denoland/deno/releases/download/{version}/deno-x86_64-pc-windows-msvc.zip"
        zip_path = os.path.join(deno_dir, "deno.zip")

        print(f"      Downloading Deno {version}...")
        urllib.request.urlretrieve(zip_url, zip_path)

        print("      Extracting...")
        with zipfile.ZipFile(zip_path, 'r') as z:
            z.extractall(deno_dir)
        os.remove(zip_path)

        os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + deno_dir
        print("      Deno installed")
        return True
    except Exception as e:
        print(f"      Failed: {e}")
        print("      Please install manually from https://deno.land/")
        return False


def check_ytdlp():
    """检查 yt-dlp，没有则自动安装"""
    print("[2/5] Checking yt-dlp...")
    try:
        import yt_dlp
        print("      yt-dlp OK")
        return True
    except ImportError:
        print("      Installing yt-dlp...")
        code = run([sys.executable, "-m", "pip", "install", "yt-dlp", "-q"])
        return code == 0


def check_cookies():
    """检查 cookies.txt"""
    print("[3/5] Checking cookies.txt...")
    if os.path.exists(COOKIES_FILE):
        print("      cookies.txt OK")
        return True

    print("      ERROR: cookies.txt not found!")
    print(f"\n  Expected at: {COOKIES_FILE}")
    print("\n  Steps to get cookies.txt:")
    print("    1. Open Chrome and login to YouTube")
    print("    2. Install: Get cookies.txt LOCALLY extension")
    print("    3. Open youtube.com, click extension -> Export")
    print("    4. Save as 'cookies.txt' in the same folder as this script")
    print()
    return False


def check_ffmpeg():
    """检查 ffmpeg，没有则自动下载"""
    print("[4/5] Checking ffmpeg...")

    if shutil.which("ffmpeg"):
        print("      ffmpeg OK (system)")
        return True, shutil.which("ffmpeg")

    local_ffmpeg = os.path.join(FFMPEG_DIR, "ffmpeg.exe")
    if os.path.exists(local_ffmpeg):
        print("      ffmpeg OK (local)")
        return True, local_ffmpeg

    print("      ffmpeg not found, auto-downloading...")
    try:
        os.makedirs(FFMPEG_DIR, exist_ok=True)
        zip_path = os.path.join(FFMPEG_DIR, "ffmpeg.zip")

        print("      Downloading ffmpeg (~80MB)...")
        urllib.request.urlretrieve(
            "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip",
            zip_path
        )

        print("      Extracting...")
        with zipfile.ZipFile(zip_path, 'r') as z:
            for name in z.namelist():
                if name.endswith("ffmpeg.exe") and '/bin/' in name.replace('\\', '/'):
                    z.extract(name, FFMPEG_DIR)
                    extracted = os.path.join(FFMPEG_DIR, name)
                    shutil.move(extracted, local_ffmpeg)
                    break

        os.remove(zip_path)
        for item in os.listdir(FFMPEG_DIR):
            item_path = os.path.join(FFMPEG_DIR, item)
            if os.path.isdir(item_path):
                shutil.rmtree(item_path, ignore_errors=True)

        if os.path.exists(local_ffmpeg):
            print("      ffmpeg installed")
            return True, local_ffmpeg
    except Exception as e:
        print(f"      Failed: {e}")

    return False, None


def download(url, ffmpeg_path=None):
    """下载视频"""
    print("[5/5] Starting download...")
    print()
    print("=" * 50)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--cookies", COOKIES_FILE,
        "--remote-components", "ejs:github",
        "--format", "bestvideo[vcodec*=avc1][height<=1080]+bestaudio[acodec*=mp4a]/best[vcodec*=avc1][height<=1080]/best",
        "--merge-output-format", "mp4",
        "--output", os.path.join(OUTPUT_DIR, "%(title)s.%(ext)s"),
        "--progress",
    ]

    if ffmpeg_path and not shutil.which("ffmpeg"):
        cmd.extend(["--ffmpeg-location", ffmpeg_path])

    cmd.append(url)

    code = run(cmd)
    print("=" * 50)
    print()

    # 精确检查本次下载的文件（而非整个目录）
    files = [f for f in os.listdir(OUTPUT_DIR)
             if f.endswith(('.mp4', '.webm', '.mkv', '.m4a'))]

    mp4_files = [f for f in files if f.endswith('.mp4')]

    if code == 0 and mp4_files:
        print("SUCCESS! Video saved to:")
        print(f"  {OUTPUT_DIR}")
        for f in sorted(mp4_files):
            filepath = os.path.join(OUTPUT_DIR, f)
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"  - {f} ({size_mb:.1f} MB)")
        return True
    elif code == 0 and files:
        print("Downloaded but may not be merged. Files:")
        for f in sorted(files):
            print(f"  - {f}")
        return True
    else:
        print("Download failed. Check error messages above.")
        return False


def main():
    parser = argparse.ArgumentParser(description="YouTube Video Downloader")
    parser.add_argument("url", nargs="?", default=DEFAULT_URL, help="YouTube video URL")
    args = parser.parse_args()

    print("=" * 50)
    print("  YouTube Video Downloader")
    print("=" * 50)
    print()

    if not check_deno():
        sys.exit(1)
    if not check_ytdlp():
        sys.exit(1)
    if not check_cookies():
        sys.exit(1)

    ffmpeg_ok, ffmpeg_path = check_ffmpeg()
    if not ffmpeg_ok:
        print("\nWARNING: ffmpeg not available.")
        choice = input("Continue anyway? [y/N]: ").strip().lower()
        if choice not in ('y', 'yes'):
            sys.exit(1)

    download(args.url, ffmpeg_path)
    print()
    input("Press Enter to exit...")


if __name__ == "__main__":
    main()
