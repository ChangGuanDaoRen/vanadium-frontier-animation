# M10 发布与验收报告（2026-12-24）

- 仓库：`ChangGuanDaoRen/vanadium-frontier-animation`（`main`）
- M9 基线 HEAD：`66d6e6eabccb6ef8cb2c1081fa6f75d2a0ca77c2`（详见 `reports/m10-baseline-audit.md`）
- 当前发布版本：**`v1.0.1`**（版本唯一来源 `data/release.json`）；基线版本 `v1.0.0` 保留
- 媒体资产：与 M9 **逐字节一致**（未重新编码）；本轮只新增/更新文档、引用、讲义、听检工具、检查器与发布包
- **最终状态：COMPLETE WITH WARNINGS — AUDIO HUMAN REVIEW PENDING**（工程/交付全部完成；W1 原始语速警告保留；14 个口播术语仍待真人听检）

## 1. M10 的目标与采用决策

| 项 | 内容 |
|---|---|
| 目标 | 把人工音频验收做成闭环、科学引用随包、一页课堂讲义、统一版本与发布包、课堂排练清单 |
| M9 媒体资产 | **逐字节未变**（`index.html`、MP4、母版 WAV、13 条句 WAV、SRT、timeline、storyboard、pacing 哈希与 M9 基线一致，见 §13） |
| 新版本 | `v1.0.1`（`data/release.json`：`media_content_changed=false`），v1.0.0 ZIP 未覆盖、未删除 |
| 配音 | 未重新生成、未换音色、未调速、未用 `atempo`、未付费 |
| 科学内容 | 未改 `data/script.json`、`data/evidence.json`、`data/sources.json` 中任何已审核内容 |
| 依赖 | 未安装新依赖（仅 Python 标准库 + 已有 Node/Chrome/playwright-core/ffmpeg） |

## 2. M9 基线审计结果

- 见 `reports/m10-baseline-audit.md`：HEAD `66d6e6e`，工作区仅历史 1 字节未跟踪文件 `PROMPT-for-gpt.txt`（未动）；`dist/SHA256SUMS.txt` 的 21 个文件重算全部一致；`temp/m4/raw`、`temp/m4/selected`、`dist/audio/lines`、`temp/m9-baseline`、`v1.0.0.zip` 均存在。

## 3. 人工听检工作台（技术设计）

- `python tools/audio_review_server.py`：Python 标准库 `http.server`，**只绑定 127.0.0.1**，默认端口 8765（`--port` 可改，`--results` 仅供测试指向临时文件）。
- 路由白名单：`GET /`（`tools/audio-review.html`）、`GET /api/state`、`GET /audio/<LXX_48k.wav>`（仅 manifest 列出的 13 个 WAV，支持 Range）；`POST /api/results` 只能写入服务器固定的结果文件（默认 `reports/audio-review-results.json`，临时文件原子 replace），绝不接受客户端路径；无目录列表、无任意文件读取。
- 页面 `tools/audio-review.html`：无外部资源、无 CDN/字体；13 句卡片（句号、tts_text、音频文件、时长、sha256 短码、重点检查、涉及术语；`<audio>` 播放/重播；`playbackRate` 固定 1× 并在 `ratechange` 强制回 1；`ended` 才记 `played_to_end`）；每句判定 pending/pass/issue/uncertain + “我已实际听过本句”勾选 + 备注；14 个口播术语的 17 个实际发音位置逐条判定与备注；3 个仅显示术语只读显示 `not_spoken / not_applicable_display_only`；`我确认…` 全局确认；保存 → POST → 服务器校验后落盘；草稿本地 localStorage。
- 实测（headless Chrome + 真实本地服务器，临时 results 文件）：13 张句卡、13 个 `<audio>`、14 个术语卡、3 行仅显示术语；WAV 可加载并播放（首句时长 3.709 s，`ended` 事件触发）；模拟“全部 pass + 确认”保存成功：行判定 `{pass:13}`、发音位置 `{pass:17}`，结果文件 13 行/14 术语且 `confirmed_human_listened=true`；测试后临时结果已删除，**未写入真实 `reports/audio-review-results.json`**。

## 4. 术语与句子的映射规则

- 映射不由 `related_line_ids` 猜测，而是由 `tools/build_review_manifest.py` 用“口播原句里出现的实际短语”逐条断言生成（`phrase in tts_text` 否则构建失败）：
- 14 个口播术语 → 17 个实际发音位置：T-001(L03)、T-002(L03,L10)、T-003(L03)、T-004(L03)、T-005(L06)、T-006(L10,L11)、T-007(L07,L08)、T-008(L08)、T-009(L07)、T-010(L11)、T-011(L12)、T-014(L12)、T-016(L10)、T-017(L11)。
- 3 个仅屏幕显示术语（T-012 `cm²/h`、T-013 `CE`、T-015 `2.28×10⁻⁷`）不列入口播位置，不得进入音频验收。
- 同一术语多句出现（Nafion 212 在 L10/L11、Å 在 L07/L08、四价在 L03/L10）必须每处单独判定，全部 pass 才算该术语通过。

## 5. review JSON 格式（`reports/audio-review-results.json`，schema 1.0）

```json
{
  "schema_version": "1.0",
  "script_version": "v004",
  "reviewed_at": "ISO-8601",
  "reviewer": "（可空字符串，不自动填姓名）",
  "confirmed_human_listened": true,
  "lines": [{"line_id":"L01","audio_file":"dist/audio/lines/L01_48k.wav","sha256":"…",
             "played_to_end":true,"human_confirmed":true,"verdict":"pass|issue|uncertain|pending",
             "notes":"","checked_at":"ISO-8601|null","term_checks":[{"term_id":"…","verdict":"…","notes":"","checked_at":"…"}]}],
  "terms": [{"term_id":"T-001","occurrences":[{"line_id":"L03","phrase":"五价","sha256":"…",
             "verdict":"pass","notes":"","checked_at":"…"}]}]
}
```
- 校验（`tools/audio_review_lib.py`）：schema/版本、13 句齐全且 sha256 等于当前 WAV、时间戳合法、非 pending 必须 `human_confirmed=true` 且带 `checked_at`、`lines[].term_checks` 与 `terms[].occurrences` 必须一致、显示类术语出现即报错。保存允许进行中的草稿；`apply` 与 `check_audio` 要求完整。

## 6. `check_audio.py` 状态逻辑修复

| 情况 | tts_verification_status | audio_review_status | 判定 |
|---|---|---|---|
| 尚未听检 | `pending_audio_test` | `human_review_required` | 允许，汇总为 WARNING `AUDIO_REVIEW=PENDING` |
| 人工确认通过 | `verified_in_audio` | `human_reviewed_pass` | 必须有完整有效的 review 记录 + `audio_review` 证据块（哈希、逐位置 verdict、日期） |
| 人工发现问题 | `failed_audio_review` | `human_reviewed_issue` | 必须有 issue 证据；汇总输出 `REVIEW REQUIRED` 且 exit 1 |
| 仅屏幕展示 | `not_spoken` | `not_applicable_display_only` | 不得进入听检结果 |
- 其它：任何非法状态对 → FAIL；`verified` 无有效记录 → FAIL；results 哈希与当前音频不一致 → FAIL；manifest 过期（哈希不符）→ FAIL；`check_audio.py` 还校验 13 MP3/WAV/日志哈希/母版/pacing。
- 另新增 `tools/apply_audio_review.py`：默认 dry-run；`--apply` 才写 `data/pronunciation.json`；全部 13 句非 pending 且术语的全部位置 pass 才写 verified，issue 写 failed，uncertain/未完成保持 pending；写入 `audio_review` 证据块（含每位置 sha256）。

## 7. 自动化测试结果

- `python -m unittest discover -s tests -v`：`tests/test_audio_review.py` 15 个用例全部 OK（覆盖：无记录、部分听检、全部通过、issue、uncertain、多句重复术语、sha 不一致、显示类术语误标、缺人工确认、非法状态对、坏 JSON、无证据的 verified、terms/lines 不一致、manifest 过期、临时目录文件往返）。
- 所有测试夹具在内存或 `tempfile.TemporaryDirectory` 中，不触碰正式 `data/pronunciation.json` 与 `reports/`。

## 8. 引用文件生成结果

- `python tools/build_references.py` → `docs/14-reference-and-evidence-sheet.md`（93 行）与 `tools/release_REFERENCES.txt`（105 行，发布包内 `REFERENCES.txt`）。
- 只列 S-001 / S-002 / S-003（含完整引用与 DOI）；S-004 未通过全文核验，不在参考文献列表（只在 `docs/14` 内部说明）。逐句映射、证据台账全表（页码/图表取自 `data/evidence.json`）、派生值（1/264、1/5）、11 条科学边界、引用格式提示。

## 9. 一页式课堂讲义生成结果

- `docs/15-classroom-one-page-handout.md` + `dist/handout/classroom-handout.html` + `dist/handout/classroom-handout.pdf`。
- PDF：A4 单页（脚本扫描 `/Count` 校验为 1 页），209040 字节；Chrome 打印生成；讲义内数字由 `tools/build_handout.py` 断言与 `data/evidence.json`、`data/script.json` 一致。
- 内容：全钒液流电池（四价态色块）→ 膜的三项作用与两难 → NPBI@HEP 关键结果表 → 结果的边界（派生值/面积电阻非电导率/3.6 Å 非简单筛分/作者解释/单电池≠电堆）→ 参考文献。视觉沿用纸面 `#F3EFE4`、墨色、价态四色。

## 10. 发布版本管理设计

- `data/release.json` 是版本唯一来源：`release_version=v1.0.1`、`release_date=2026-12-24`、`script_version=v004`、`pacing_version=p1`、`baseline_release=v1.0.0`、`release_status=COMPLETE_WITH_WARNINGS`、`media_content_changed=false`、各交付物路径、`zip_path`、`audio_review_status=PENDING`、warnings、previous_releases（v1.0.0 保留）。
- `tools/package_release.py`、`tools/check_final_assets.py`、README/发布说明/报告均从该文件读取版本；`package_release.py --version` 若与 release.json 不一致直接 FAIL。

## 11. v1.0.1 ZIP 内部文件清单

- 路径：`dist/release/vanadium-frontier-animation-v1.0.1.zip`；大小 28106924 字节（26.80 MB）；9 个条目：

| 条目 | 字节 |
|---|---:|
| `vanadium-frontier-animation-v1.0.1/README.txt` | 4,545 |
| `vanadium-frontier-animation-v1.0.1/vanadium-frontier-animation.mp4` | 19,562,047 |
| `vanadium-frontier-animation-v1.0.1/vanadium-frontier-animation.srt` | 1,233 |
| `vanadium-frontier-animation-v1.0.1/index.html` | 60,661 |
| `vanadium-frontier-animation-v1.0.1/REFERENCES.txt` | 9,957 |
| `vanadium-frontier-animation-v1.0.1/CLASSROOM-HANDOUT.pdf` | 209,040 |
| `vanadium-frontier-animation-v1.0.1/audio/vanadium_voiceover_48k_mono.wav` | 8,307,244 |
| `vanadium-frontier-animation-v1.0.1/QUALITY-NOTES.txt` | 3,839 |
| `vanadium-frontier-animation-v1.0.1/SHA256SUMS.txt` | 707 |

- 不含原始 MP3、源码、PNG 帧、缓存、`.git`、临时结果；ZIP 时间戳固定为 2026-12-24 00:00:00（PDF 由 Chrome 打印生成，字节可能随打印环境变化）。
- v1.0.0 ZIP 未改动：`dist/release/vanadium-frontier-animation-v1.0.0.zip` 仍在（sha256 与 M9 相同，见 §13）。

## 12. ZIP 的 SHA-256

- `dist/release/vanadium-frontier-animation-v1.0.1.zip`：`7fdf6089de40abfa3e746bf558b1547b75ff12e9c09a3bd5f1238719c7d94e9f`
- 校验方式：`tools/package_release.py` 写入后 `zipfile.testzip()`（CRC）→ 解压 `temp/m10-zip-check/` → 逐文件 SHA-256 与源文件比较 → 包内 `SHA256SUMS.txt` 与解压内容一致 → 条目数=9、无绝对路径/`..`、无禁用扩展名；`tools/check_final_assets.py` 再次打开 ZIP 复核每项哈希与必需条目。

## 13. 全部媒体文件哈希（确认 M9 资产逐字节未变）

| 文件 | SHA-256 | 与 M9 基线 |
|---|---|---|
| `index.html` | `7f2dce4005171a5b7e16692adc5b68ed0669284eb50084c7c0e6a15ce3c2a827` | **变化** |
| `dist/vanadium-frontier-animation.mp4` | `8fe58f1a270896e803fa35d3b162fee1c560345535bc8df65fbfcb6426f6c63a` | **变化** |
| `dist/audio/vanadium_voiceover_48k_mono.wav` | `57b3c352389ddbcd55f2494f95c5ba61aef2304bc71e8bc12f6e82d73605799a` | **变化** |
| `dist/vanadium-frontier-animation.srt` | `0421228b4eddc8e706819d598e4310a79b20ca80e82217d7de76cb9b892d1d91` | **变化** |
| `data/timeline.json` | `43f49f14205d0b77a02f7089a26fabc793818aaf6299ccec94da984e44ad3d0c` | **变化** |
| `data/storyboard.json` | `6008c7a3b9fdedcfd9d5de76479f0264ed047622f8bf7d4857e494345ca5d425` | **变化** |
| `data/pacing.json` | `5e8ccc70dde97279faea2fb3de9bc62685aa1c4669f205156409f086d40c199e` | 新增/本轮生成 |
| `dist/handout/classroom-handout.pdf` | `5b8bc16d399e7b8cb4b4ecf45a631bd2451bd0445fdf9f921eb1aa6c177d46d5` | 新增/本轮生成 |
| `dist/handout/classroom-handout.html` | `18d32e4e63a64b127462a4fb6ad5a2e6e1d7718995e5583e2330626ae42d317b` | 新增/本轮生成 |
| `dist/release/vanadium-frontier-animation-v1.0.0.zip` | `03f004e4bfc30cf52f67698a0a2deda9140152330f6108d57f32c5def64ad99b` | 新增/本轮生成 |
| `dist/release/vanadium-frontier-animation-v1.0.1.zip` | `7fdf6089de40abfa3e746bf558b1547b75ff12e9c09a3bd5f1238719c7d94e9f` | 新增/本轮生成 |
| `dist/audio/lines/L01_48k.wav` | `92963053b92e26363b5795accb43dd336d09c5818e00405beb8b463ea5b90a4d` | 一致 |
| `dist/audio/lines/L02_48k.wav` | `8eaa3b54e952b5c206d7736d3dc7c4346510a2dbc46116faf99326f10042261c` | 一致 |
| `dist/audio/lines/L03_48k.wav` | `497620fb0071ff3590a2c75e23726882747ffa168fee582c3b9b0a78cf654bb5` | 一致 |
| `dist/audio/lines/L04_48k.wav` | `f328c5fb95cdf7abe626a98e52e02783fa2072e3a5d27399f6016f991a14b5f3` | 一致 |
| `dist/audio/lines/L05_48k.wav` | `bac8553afde5983e6dc936e0903ea4b560db2e6466b1b42dca1ef8382759d99d` | 一致 |
| `dist/audio/lines/L06_48k.wav` | `08a932f5e23b815d50ca5a949549c770cf174037b2071c7bab0733301387b829` | 一致 |
| `dist/audio/lines/L07_48k.wav` | `7842cbfbe0acb381a7e996595f45a1699efa9fa4835fc0d012377f6376c78a22` | 一致 |
| `dist/audio/lines/L08_48k.wav` | `a8d895023634f22319378511bf2fd291c2ec4f90d5f73936ae08a73cf6bf5a75` | 一致 |
| `dist/audio/lines/L09_48k.wav` | `c12e949d8c23b755155e808b4fd9710ff55607f0775c5d0279416d39ce5ecacb` | 一致 |
| `dist/audio/lines/L10_48k.wav` | `2137ce9feb51f9a66255920f346fb819c2f07e91b41631bf5b2e3f1d13f52f6e` | 一致 |
| `dist/audio/lines/L11_48k.wav` | `8ca61f6e165033dee62ca8d43da12448a24c10b5b611ba9739fe44522e99aae9` | 一致 |
| `dist/audio/lines/L12_48k.wav` | `61865ae7b60460b82808d38f3ab9fe688f6f464e0743931f86fd273e90f82083` | 一致 |
| `dist/audio/lines/L13_48k.wav` | `f9c30982efe1eadeafbdaf06b89d876b4927dacf84fe2fc5c8bea98cfea8eac3` | 一致 |

## 14. `validate_all.py` 完整输出

```text
check                                                                   exit  status          detail
--------------------------------------------------------------------------------------------------------------------------------------------
python tools/check_evidence.py                                             0  PASS            PASS
python tools/check_script.py                                               0  PASS            PASS
python tools/check_audio.py                                                0  WARNING         PASS; AUDIO HUMAN REVIEW PENDING (14 spoken terms not yet human-review
python tools/check_timeline.py                                             0  PASS            PASS
python tools/check_storyboard.py                                           0  PASS            PASS
python tools/check_final_assets.py                                         0  PASS            PASS
python -m unittest discover -s tests                                       0  PASS            OK
node tools/asset-live-check.mjs index.html                                 0  PASS            CLEAN
node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts/layout-check.mjs index.html --every 0.1     0  PASS            CLEAN: no text collisions in 866 sampled frames (every 0.1s).
node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts\asset-audit.mjs (static scan)     0  WARNING         0 static hits; live check mis-flags the page's own request on Windows 

TOTAL checks=10 fail=0 skip=0 warning=2
WARNING: python tools/check_audio.py -> PASS; AUDIO HUMAN REVIEW PENDING (14 spoken terms not yet human-reviewed)
WARNING: node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts\asset-audit.mjs (static scan) -> 0 static hits; live check mis-flags the page's own request on Windows file://
VALIDATION: PASS (with warnings)
```

## 15. 课堂排练清单

- `docs/16-classroom-rehearsal-checklist.md`：播放前（文件/SHA-256/比例/分辨率/全屏/声音设备/音量/倍速/通知）、声画抽查（L01、L03、L06、L07/L08、L09、L10、L11、L12、L13 + 停顿 + 片尾 + SRT）、现场记录表（投影/播放器/声音设备/结果/问题/是否可播）、应急处理。
- 该清单只能由用户在真实教室完成；Pi 未测试真实投影仪与教室音响。

## 16. 尚未解决的问题

| 编号 | 问题 | 状态 |
|---|---|---|
| R1 | 人工听检未完成：14 个口播术语（17 个位置）无真人判定 | `AUDIO HUMAN REVIEW PENDING`；`data/pronunciation.json` 保持 pending；工具已就绪（见 §3–§7） |
| W1 | 原始语音语速 4.50 字/秒，L08–L13 六句 4.72–5.05 字/秒 > 4.5 硬上限 | **保留**（M9 停顿只改善整体呈现节奏至 ≈3.80 字/秒；本轮不重生成、不变速、不付费） |
| R2 | 课堂真机投影/音响测试 | 未执行（只能用户现场完成，清单见 `docs/16`） |
| W4 | 技能 `asset-audit.mjs` 的 Windows `file://` live 检查误报页面自身请求 | 静态扫描 0 hit；live 检查由 `tools/asset-live-check.mjs` 承担（CLEAN） |
| W6 | MP4 的 `color_primaries` / `color_transfer` 标签为 unknown（`color_range=tv`、`color_space=bt709` 正常） | 源于 M7 冻结成片；HD 播放器默认按 bt709 处理，画面正常；因本轮冻结媒体资产，不重新编码，`check_final_assets.py` 记为 WARNING 而非 FAIL |

## 17. 当前最终状态

**COMPLETE WITH WARNINGS — AUDIO HUMAN REVIEW PENDING**

- 工程完成：听检工作台 + review JSON 校验 + check_audio 状态机 + 15 个单元测试 + 引用文件 + 一页讲义（HTML/PDF）+ 统一版本（v1.0.1）+ ZIP 校验 + 排练清单 + 全套文档；`validate_all.py` 全部检查通过（布局检查 CLEAN）。
- 未完成（只能人做）：14 个口播术语的真人听检；真实教室投影与音响测试。
- 保留警告：W1 原始语音语速（4.50 字/秒，六句超 4.5）。


---

## M11 审核勘误（2026-12-24 追加；原表保留不改写历史）

**问题**：§13 的“与 M9 基线”一列把 `index.html`、MP4、母版 WAV、SRT、`timeline.json`、`storyboard.json`、
`pacing.json`、`v1.0.0.zip` 标成“变化/新增”，但表内 hash 与 M9 发布报告（`docs/12-m9-release-report.md` §19）记录的
M9 正式 hash 完全相同。**原因**：M10 生成该表时误把 `temp/m9-baseline/SHA256SUMS.txt`（M9 开始前保存的 M8 `dist` 清单，
含 `dist/` 前缀与 M8 时期哈希）当作 M9 基线；且 M9 自身在 M8 基础上更新过这些文件，导致比较对象错位。
**正确基线**应以 `docs/12-m9-release-report.md` §19 的 M9 正式 hash（同 `temp/m9-baseline/SHA256SUMS.pre-m11.txt` 的 M9 记录）为准。

| 文件 | §13 原标注 | M9 正式 hash（docs/12 §19） | M10 实际 hash | 实际关系 |
|---|---|---|---|---|
| `index.html` | 变化 | `7f2dce4005171a5b7e16692adc5b68ed0669284eb50084c7c0e6a15ce3c2a827` | `7f2dce4005171a5b7e16692adc5b68ed0669284eb50084c7c0e6a15ce3c2a827` | **一致 / unchanged** |
| `dist/vanadium-frontier-animation.mp4` | 变化 | `8fe58f1a270896e803fa35d3b162fee1c560345535bc8df65fbfcb6426f6c63a` | 同左 | **一致 / unchanged**（M10 时；M11 仅容器元数据重封装，见 docs/18） |
| `dist/audio/vanadium_voiceover_48k_mono.wav` | 变化 | `57b3c352389ddbcd55f2494f95c5ba61aef2304bc71e8bc12f6e82d73605799a` | 同左 | **一致 / unchanged** |
| `dist/vanadium-frontier-animation.srt` | 变化 | `0421228b4eddc8e706819d598e4310a79b20ca80e82217d7de76cb9b892d1d91` | 同左 | **一致 / unchanged** |
| `data/timeline.json` | 变化 | `43f49f14205d0b77a02f7089a26fabc793818aaf6299ccec94da984e44ad3d0c` | 同左 | **一致 / unchanged** |
| `data/storyboard.json` | 变化 | `6008c7a3b9fdedcfd9d5de76479f0264ed047622f8bf7d4857e494345ca5d425` | 同左 | **一致 / unchanged** |
| `data/pacing.json` | 新增/本轮生成 | `5e8ccc70dde97279faea2fb3de9bc62685aa1c4669f205156409f086d40c199e` | 同左 | **一致 / unchanged**（M9 已引入） |
| `dist/release/vanadium-frontier-animation-v1.0.0.zip` | 新增/本轮生成 | `03f004e4bfc30cf52f67698a0a2deda9140152330f6108d57f32c5def64ad99b` | 同左 | **一致 / unchanged**（M9 产物，M10 未改） |
| `dist/handout/classroom-handout.html` / `.pdf` / `v1.0.1.zip` | 新增/本轮生成 | （M9 不存在） | 见 §19 | **新增 / added**（M10 新增，正确） |

修正后结论：M10 的正式媒体资产与 M9 **逐字节一致**（M9 §13 该结论本身成立）；仅讲义 HTML/PDF 与 v1.0.1 ZIP 为 M10 新增。
重新计算时间：2026-12-24（M11 执行时用 `sha256sum` 逐文件重算）。
