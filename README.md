# YouTube 视频下载器

两个 Python 脚本，用于下载 YouTube 视频。支持 Windows / macOS / Linux。

## 文件说明

| 文件 | 用途 | 是否需要 cookies |
|------|------|------------------|
| `download_video.py` | 主力下载器，自动处理依赖 | 是 |
| `download_youtube.py` | 轻量下载器，交互式使用 | 否 |

## 环境要求

- Python 3.8+
- 网络能访问 YouTube

## 使用方法

### 1. download_video.py（推荐）

功能最全，自动安装 Deno、yt-dlp、ffmpeg，支持绕过 YouTube 反机器人验证。

```bash
# 下载默认视频
python download_video.py

# 下载指定视频
python download_video.py "https://www.youtube.com/watch?v=xxxxx"
```

**前置条件**：脚本同目录下需有 `cookies.txt`（用于绕过 YouTube 登录验证）

**获取 cookies.txt 方法**：
1. Chrome 安装扩展 [Get cookies.txt LOCALLY](https://chrome.google.com/webstore/detail/cclelndahbckofkjlflfgilcmhsdjenl)
2. 打开 [youtube.com](https://youtube.com) 并登录账号
3. 点击扩展图标 → Export
4. 保存为 `cookies.txt`，放在脚本同目录

### 2. download_youtube.py（备用）

无需 cookies，适合网络环境未被 YouTube 标记的情况。

```bash
# 交互式输入链接
python download_youtube.py

# 直接下载指定视频
python download_youtube.py "https://www.youtube.com/watch?v=xxxxx"

# 批量下载多个视频
python download_youtube.py URL1 URL2 URL3
```

## 输出目录

视频下载到脚本所在目录的 `youtube_downloads/` 文件夹内（自动创建）。

## 特性

- 自动下载并配置 Deno、yt-dlp、ffmpeg
- 强制 H.264 编码，兼容性最好
- 限制最高 1080P，平衡质量与文件大小
- 脚本可放在任意位置运行，输出始终在同一目录

## 注意事项

- 仅供个人学习使用，请遵守当地版权法规
- 下载受版权保护的内容可能违法
- 频繁批量下载可能导致 IP 被临时限制
