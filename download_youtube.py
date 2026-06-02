#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube 视频下载器（交互式，无需 cookies）
用法:
    python download_youtube.py              # 交互式输入链接
    python download_youtube.py URL          # 直接下载指定链接
    python download_youtube.py URL1 URL2    # 批量下载多个链接
"""

import os
import sys
import re
import argparse

# ============ 配置（相对脚本所在目录）============
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(SCRIPT_DIR, "youtube_downloads")


def ensure_ytdlp():
    """检查并自动安装 yt-dlp"""
    try:
        import yt_dlp
        return yt_dlp
    except ImportError:
        print("正在安装依赖 yt-dlp...")
        os.system(f"{sys.executable} -m pip install yt-dlp -q")
        import yt_dlp
        return yt_dlp


def sanitize_filename(name: str) -> str:
    """清理文件名中的非法字符"""
    return re.sub(r'[\\/*?:"<>|]', "", name)


def download(url: str, yt_dlp_module):
    """下载单个视频"""
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    def progress_hook(d):
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', '0%').strip()
            speed = d.get('_speed_str', 'N/A')
            eta = d.get('_eta_str', 'N/A')
            print(f"\r  ↳ 进度: {percent} | 速度: {speed} | 剩余: {eta}", end='', flush=True)
        elif d['status'] == 'finished':
            print(f"\n  ✓ 下载完成，正在合并/处理...")

    ydl_opts = {
        'format': 'bestvideo[vcodec*=avc1][height<=1080]+bestaudio[acodec*=mp4a]/best[vcodec*=avc1][height<=1080]/best',
        'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
        'merge_output_format': 'mp4',
        'progress_hooks': [progress_hook],
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp_module.YoutubeDL(ydl_opts) as ydl:
            print(f"正在获取视频信息...")
            info = ydl.extract_info(url, download=False)
            title = info.get('title', '未知标题')
            duration = info.get('duration', 0)
            uploader = info.get('uploader', '未知作者')

            print(f"\n{'='*50}")
            print(f"  标题: {title}")
            print(f"  作者: {uploader}")
            print(f"  时长: {duration//60}分{duration%60}秒" if duration else "  时长: 未知")
            print(f"{'='*50}\n")

            confirm = input("确认下载? [Y/n]: ").strip().lower()
            if confirm in ('', 'y', 'yes'):
                ydl.download([url])
                print(f"\n✅ 已保存到: {DOWNLOAD_DIR}")
            else:
                print("已取消")

    except yt_dlp_module.utils.DownloadError as e:
        err = str(e)
        if "Video unavailable" in err:
            print("❌ 视频不存在或已被删除")
        elif "Private video" in err:
            print("❌ 这是私人视频，无法下载")
        elif "Sign in" in err or "age-restricted" in err:
            print("❌ 该视频需要登录或有年龄限制")
            print("   提示: 使用 download_video.py（需要 cookies.txt）")
        else:
            print(f"❌ 下载失败: {err}")
    except Exception as e:
        print(f"❌ 错误: {e}")


def main():
    parser = argparse.ArgumentParser(description="YouTube 视频下载器")
    parser.add_argument("urls", nargs="*", help="YouTube 视频链接（可多个）")
    args = parser.parse_args()

    yt_dlp_module = ensure_ytdlp()

    print("=" * 50)
    print("   YouTube 视频下载器")
    print("=" * 50)
    print()

    if args.urls:
        # 命令行传入链接，批量下载
        for url in args.urls:
            print(f"\n正在处理: {url}")
            download(url, yt_dlp_module)
            print()
    else:
        # 交互式模式
        while True:
            url = input("粘贴 YouTube 链接 (或输入 q 退出): ").strip()

            if url.lower() in ('q', 'quit', 'exit'):
                break
            if not url:
                continue
            if "youtube.com" not in url and "youtu.be" not in url:
                print("⚠️ 链接看起来不像 YouTube 地址，请检查\n")
                continue

            download(url, yt_dlp_module)
            print()

    print("再见!")


if __name__ == "__main__":
    main()
