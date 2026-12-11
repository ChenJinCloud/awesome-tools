# video-resize-1080p

> 把视频等比缩小到 **≤1920×1080**，一条命令，不写参数。

## 为什么有这个东西

我想在即刻 build in public 发开发过程的 demo 录屏，但 Windows 原生录屏工具在高 DPI 屏上录出来是 `3464×2006` 这种超屏分辨率，即刻有分辨率上限，发不了。

手动跑 FFmpeg 每次都要查命令、算长宽、兜偶数、填参数，烦。于是固化成一条命令 —— 丢文件进去，输出一个 ≤1920×1080 的版本，完事。

如果你也在即刻 / 小红书 / X / 公众号 发视频被卡尺寸，这个小工具拿去用。

## 功能

- 输入一个视频文件
- 若原始分辨率超过 1920×1080，等比缩小到刚好放进 1920×1080 框内（libx264 CRF 23 + AAC 128k 重编码，自动兜底 h264 要求的偶数尺寸）
- 若原始分辨率已 ≤ 1920×1080，走 `-c copy` 流复制（不重编，秒出）
- 写入 `+faststart`，利于网页 / 即刻在线播放
- 输出到新文件，不动源文件

## 依赖

- Python 3.8+
- [FFmpeg](https://ffmpeg.org/)（在 PATH 里；或设 `FFMPEG` / `FFPROBE` 环境变量；Windows 下也会自动在 winget `Gyan.FFmpeg` 默认安装路径查找）

## 使用

```bash
python video_resize.py <input> [output] [-y] [--crf 23] [--preset medium]
```

- `input`：待处理的视频文件
- `output`：可选，省略则输出到 `<同目录>/<原名>_1080p.mp4`
- `-y`：覆盖已存在的输出
- `--crf`：x264 质量参数，越小越高清（默认 23，合理区间 18–28）
- `--preset`：x264 速度/压缩比预设（默认 `medium`）

## 实跑样例

```bash
python video_resize.py "path/to/screen-recording.mp4" -y
```

```
source: 3464x2006
→ 1864x1080
662 MB / 181 s  →  7.0 MB / 181 s
耗时 ~65 秒（x264 CRF 23 / medium，2.77× 实时）
```

从无法上传到即刻，到 7 MB 可直接发。

## License

MIT
