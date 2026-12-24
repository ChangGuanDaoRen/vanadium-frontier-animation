# M10 执行前基线审计

- 日期：2026-12-24
- 实际 HEAD：`66d6e6eabccb6ef8cb2c1081fa6f75d2a0ca77c2`（`main`，与 `origin/main` 同步）
- 分支：`main`
- 工作区：除历史遗留的 1 字节未跟踪文件 `PROMPT-for-gpt.txt`（2026-12-23 16:41，保持原样，未改未删未提交）外干净
- 最近提交：`66d6e6e`（M9 docs）← `9ff3823`（M9 test）← `db17d49`（M9 fix）← `a9dc6a5`（M8）← `64d1dcf`（M7）

## 1. M9 媒体文件完整性（对照 `dist/SHA256SUMS.txt`）

全部 21 个文件哈希逐一重算，**全部一致**：

| 文件 | SHA-256 | 状态 |
|---|---|---|
| `index.html` | `7f2dce4005171a5b7e16692adc5b68ed0669284eb50084c7c0e6a15ce3c2a827` | OK |
| `dist/vanadium-frontier-animation.mp4` | `8fe58f1a270896e803fa35d3b162fee1c560345535bc8df65fbfcb6426f6c63a` | OK |
| `dist/audio/vanadium_voiceover_48k_mono.wav` | `57b3c352389ddbcd55f2494f95c5ba61aef2304bc71e8bc12f6e82d73605799a` | OK |
| `dist/vanadium-frontier-animation.srt` | `0421228b4eddc8e706819d598e4310a79b20ca80e82217d7de76cb9b892d1d91` | OK |
| `data/timeline.json` | `43f49f14205d0b77a02f7089a26fabc793818aaf6299ccec94da984e44ad3d0c` | OK |
| `data/storyboard.json` | `6008c7a3b9fdedcfd9d5de76479f0264ed047622f8bf7d4857e494345ca5d425` | OK |
| `data/pacing.json` | `5e8ccc70dde97279faea2fb3de9bc62685aa1c4669f205156409f086d40c199e` | OK |
| `dist/audio/lines/L01_48k.wav` … `L13_48k.wav` | 13 枚哈希全部一致（见 `dist/SHA256SUMS.txt`） | OK |
| `dist/release/vanadium-frontier-animation-v1.0.0.zip` | `03f004e4bfc30cf52f67698a0a2deda9140152330f6108d57f32c5def64ad99b` | OK |

## 2. 本地资产清点

| 资产 | 位置 | 数量/状态 |
|---|---|---|
| 原始 MP3（熊大 / S3 Pro） | `temp/m4/raw/L01_a.mp3` … `L13_a.mp3` | 13 条，齐 |
| 选中 MP3 | `temp/m4/selected/L01.mp3` … `L13.mp3` | 13 条，齐 |
| 逐句 48 kHz WAV | `dist/audio/lines/L01_48k.wav` … `L13_48k.wav` | 13 条，齐 |
| 旁白母版 WAV | `dist/audio/vanadium_voiceover_48k_mono.wav` | 8,307,244 字节，86.5333 s |
| 成片 MP4 | `dist/vanadium-frontier-animation.mp4` | 19,562,047 字节，86.533333 s，2596 帧 |
| SRT | `dist/vanadium-frontier-animation.srt` | 1,233 字节，13 条 |
| HTML 母版 | `index.html` | 60,661 字节 |
| M9 基线备份 | `temp/m9-baseline/` | 存在（含 BASELINE-SHA256SUMS.txt、M8 的 MP4/WAV/SRT/HTML/timeline/storyboard 与 13 条 WAV） |
| v1.0.0 ZIP | `dist/release/vanadium-frontier-animation-v1.0.0.zip` | 存在，27,890,612 字节，6 个条目（README.txt、index.html、mp4、srt、audio/wav、SHA256SUMS.txt） |

## 3. 依赖检测

| 工具 | 版本 / 状态 |
|---|---|
| Node | v26.13.1 |
| Python | 3.13.17（标准库可用：`http.server`、`zipfile`、`wave`、`unittest`） |
| ffmpeg / ffprobe | 9.1-full |
| Chrome / playwright-core | 已装（M8/M9 渲染与布局检查用过） |
| Pandoc | 3.14（可用，但本轮讲义 PDF 用 Chrome/Playwright 打印，不引入 LaTeX） |
| 动画技能目录 | `C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts` 存在（`JS_ANIMATION_SKILL_DIR` 未设置） |

未安装任何新依赖。

## 4. 当前剩余问题（M10 待处理）

1. **人工音频听检未完成**：14 个口播术语全部 `pending_audio_test` / `human_review_required`；当前没有试听工作台；`tools/check_audio.py` 把所有口播术语硬编码为必须 pending，人工听完改为 verified 反而会报错 → M10.1 修复并加测试。
2. **科学引用未随包**：ZIP 内没有参考文献与来源映射 → M10.2 生成 `REFERENCES.txt`。
3. **无课堂一页讲义** → M10.3 生成 HTML + PDF。
4. **版本号分散**：`package_release.py` 默认 `v1.0.0`、`check_final_assets.py` 硬编码 v1.0.0 zip 路径 → M10.4 引入 `data/release.json`（v1.0.1）。
5. **`validate_all.py` 硬编码技能绝对路径** → M10.6 改为环境变量/探测/候选，缺失记为 SKIP。
6. **无课堂现场排练清单** → M10.7 新增。
7. W1（原始语速 4.50 字/秒、六句超 4.5）继续保留；本轮不重生成配音、不变速、不付费。
