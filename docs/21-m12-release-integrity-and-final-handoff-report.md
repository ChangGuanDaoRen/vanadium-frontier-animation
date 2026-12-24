# M12 发布链路事务安全、听检状态修复与最终课堂验收交接报告（2026-12-24）

- 仓库：`ChangGuanDaoRen/vanadium-frontier-animation`，分支 `main`
- M12 执行基线 HEAD：`eb79cdccacb8597ef0c664d52490b787156151f7`（M11 最终提交，`origin/main` 同步）
- 基线备份：`temp/m12-baseline/`（MP4、v1.0.0/v1.0.1/v1.0.2 ZIP、母版 WAV、13 条逐句 WAV、SRT、index.html、handout HTML/PDF、timeline/storyboard/pacing/release/pronunciation/manifest/script/evidence/sources JSON、`SHA256SUMS.txt` 32 行；不进 Git）
- **M12 最终状态：M12 ENGINEERING COMPLETE — AUDIO HUMAN REVIEW PENDING / CLASSROOM HARDWARE TEST PENDING**
- 正式发布版本保持 **v1.0.2**（未生成 v1.0.3；M12 是工程源码/检查器修复，正式媒体与 ZIP 逐字节不变）

## 1. M12 实际执行基线与 Git 状态

- 执行前：`git status --short` 仅有未跟踪历史文件 `PROMPT-for-gpt.txt`（全程未改未删未提交）；分支 `main`；HEAD `eb79cdc` 与 `origin/main` 一致；未用 reset --hard / clean -fd / force push，未删除任何历史文件。
- 提交链（本文件所在提交之前，均已推送 `origin/main`）：

| 提交 | 说明 |
|---|---|
| `4d45c45` | fix(m12): prevent audio review UI from misreporting all pass |
| `73bbb43` | test(m12): update audio review state regression coverage |
| `6dc9472` | feat(m12): centralize safe release zip validation |
| `230868f` | fix(m12): make release packaging transactional |
| `65a730e` | test(m12): verify release archive integrity and rollback safety |
| `f1f031d` | fix(m12): enforce BT709 metadata before MP4 promotion |
| `403b64b` | test(m12): expand final acceptance regression suite |
| `713a320` | docs(m12): add final human acceptance runbook |
| `（本文件提交）` | docs(m12): finalize release integrity and handoff report |

## 2. M11 审计结论（本轮修复的实际问题）

| # | 问题（M11 遗留） | 影响 | 本轮修复 |
|---|---|---|---|
| 1 | `tools/audio-review.html` `overallState()` 第二个 `ALL_PASS` 分支只查 `c.uncertain`（术语位置），未查 `c.ls.uncertain`（整句音频质量） | **13 句 pass、17 位置 pass、但某句整句 uncertain 时页面误报 ALL_PASS** | 重写统一状态机（见 §3） |
| 2 | 页面硬编码 `occJudged === 17` | 术语位置数量变化后统计错误 | 动态 `expectedOcc = Σ line.term_occurrences.length`（见 §3） |
| 3 | `audio_review_lib.overall_state()` 未要求 `global_confirmed` / 未区分未完整提交；状态名 `PENDING` 与页面不一致 | 全判定但 `confirmed_human_listened=false` 也返回 ALL_PASS；页面 DRAFT 与后端 PENDING 不一致 | 统一词汇 DRAFT / REVIEW_REQUIRED / READY_TO_APPLY / ALL_PASS；未完整提交一律 DRAFT；服务器 `/api/state` 返回派生 state（见 §3、§4） |
| 4 | `tools/package_release.py` 先 `tmp_out.replace(out)` 再校验，且用 `extractall()` | 校验失败时旧正式 ZIP 已被替换 | 候选 ZIP 先完整验证→通过后才原子替换；已有不同内容的正式 ZIP 默认拒绝覆盖（见 §6） |
| 5 | `check_final_assets.py`、`classroom_preflight.py` 各自维护 ZIP 验证并 `extractall()` | 三套规则、先解压后检查、路径穿越风险 | 统一 `tools/release_zip.py`，全程内存读取、不解压（见 §5） |
| 6 | `check_final_assets.py` 检查失败时仍覆盖 `dist/SHA256SUMS.txt` | 无效资产生成正式 manifest | 只有全部检查通过才原子写；失败只写 `temp/m12-failed-manifest.txt`（见 §7） |
| 7 | `render-film.mjs` 最终 probe 未查色彩字段；libx264 编码未传 VUI 标签 | 渲染器自己发现不了容器丢失 BT.709 标签；新渲染的码流缺少 primaries/transfer | probe 扩展 4 字段 + 提升前强制校验；编码加 `-x264-params`；坏候选删除、旧 MP4 不动（见 §8） |
| 8 | `release_state.main --apply` 直接 `write_text` | 写入非原子 | 候选 JSON 复解析校验 + 唯一临时文件 + fsync + os.replace；有结构问题拒绝写（见 §9） |
| 9 | `release_state` W7 只看 `classroom_hardware_test_status`；W2 不区分 ALL_PASS 未 apply | 无现场记录也能清掉 W7；ALL_PASS 但未同步 pronunciation 时不提示 | W7 需 `passed` + 记录文件存在；ALL_PASS 未 apply 生成 W2 提示（见 §9） |
| 10 | `classroom_preflight.py` 输出硬编码 PENDING | 真实结果变化时不准确 | 全部由 `release_state.derive()` 动态输出（见 §7） |
| 11 | 技能 `asset-audit.mjs` 无 static-only 模式，Windows `file://` 把页面自身 `?render` 请求误报 | 已知工具限制 | 保留静态扫描（0 hit）与 `asset-live-check.mjs` 为阻断检查；`validate_all` 标 `WARNING / KNOWN_TOOL_LIMITATION`，不伪装 PASS（见 §10） |

## 3. 音频听检页面 ALL_PASS 误报漏洞与修复

- 文件：`tools/audio-review.html`。`counts()` 新增 `expectedOcc`（由 manifest 行 `term_occurrences` 求和）、`allPlayed`、`lineCount`；进度/表头/“已判位置”全部动态显示（不再写死 13/14/17）。
- `overallState()` 统一判断顺序（页面与后端语义一致）：
  1. 任一当前 WAV 哈希与 manifest 不一致 → `STALE_AUDIO`；
  2. 任一整句 `issue` 或任一术语位置 `issue` → `REVIEW_REQUIRED`；
  3. 未全部判定 / 有句子未人工确认 / 非 pending 判定未播放到结束 / 未勾选全局确认 / 没有完整提交（`state.completeSubmitted=false`）→ `DRAFT`；
  4. 13 句全 pass、17 位置全 pass、无 uncertain、完整提交有效 → `ALL_PASS`；
  5. 其余（全部判定且完整提交、存在 uncertain、无 issue）→ `READY_TO_APPLY`。
- **整句 uncertain + 全部术语 pass：页面显示 `READY_TO_APPLY`（或 `DRAFT` 未完整提交时），绝不显示 `ALL_PASS`**；术语 uncertain 同样 `READY_TO_APPLY`。
- 编辑任意判定/确认/术语判定会清除 `completeSubmitted`（必须重新完整提交）；部分保存后 `completeSubmitted=false`；完整提交成功 `state.confirmed=true, completeSubmitted=true`；刷新从服务器恢复（`confirmed_human_listened` → `completeSubmitted`）。
- 页面显示的状态与服务器派生状态一致：`tools/audio_review_lib.py` `overall_state(summary)` 改为 `REVIEW_REQUIRED / DRAFT / ALL_PASS / READY_TO_APPLY`（`ALL_PASS` 要求 `all_reviewed` + `all_pass`（13 句 pass 与全部位置 pass，无 issue/uncertain）+ `global_confirmed`）。`tools/audio_review_server.py` `/api/state` 返回 `state`（哈希不一致为 `STALE_AUDIO`，无结果 `DRAFT`），POST 响应同样返回派生 state。
- `tools/check_audio.py` 同步两维度状态：`LINE_AUDIO_REVIEW` / `TERM_PRONUNCIATION_REVIEW` / `OVERALL_AUDIO_REVIEW` 使用同一词汇（`DRAFT` / `READY_TO_APPLY` / `ALL_PASS` / `REVIEW_REQUIRED`）；results 中存在 issue 而未 apply 时仍立即 `REVIEW_REQUIRED` 并提示；完整全 pass 未 apply 时 `ALL_PASS` + WARNING 提示运行 apply。

### 页面 / 后端状态一致性对照（M12 语义）

| 场景 | 页面 | 服务器 `/api/state` / POST | `check_audio` / `release_state` |
|---|---|---|---|
| 尚未听检 | DRAFT | DRAFT | DRAFT（W2 pending） |
| 部分听检（保存） | DRAFT | DRAFT | DRAFT |
| 全部判定但未完整提交 | DRAFT | DRAFT | DRAFT |
| 全部 pass + 完整提交 | ALL_PASS | ALL_PASS | ALL_PASS（apply 前 WARNING） |
| 整句 uncertain + 术语全 pass | READY_TO_APPLY | READY_TO_APPLY | READY_TO_APPLY（W2 uncertain，不通过） |
| 术语 uncertain | READY_TO_APPLY | READY_TO_APPLY | READY_TO_APPLY |
| 整句 issue / 术语 issue | REVIEW_REQUIRED | REVIEW_REQUIRED | REVIEW_REQUIRED（RELEASE REVIEW REQUIRED） |
| 音频 hash 变化 | STALE_AUDIO | STALE_AUDIO（POST 409 `stale_audio`） | REVIEW_REQUIRED + `stale_audio=true` |

## 4. 浏览器回归测试（真实 Chrome + 真实本地服务器，临时结果文件）

- 脚本：`node tools/test_audio_review_browser.mjs`（33 项 `ok`，退出码 0，输出 `BROWSER TEST: PASS`）。
- 使用临时目录中的 results / manifest；**真实 `reports/audio-review-results.json` 未创建、`data/pronunciation.json` 未触碰**（脚本末尾断言）。
- 覆盖场景：初始 DRAFT；部分保存 DRAFT（`confirmed_human_listened=false`，L01 pass）→ 刷新从服务器恢复；13 句全 pass + 17 位置 pass + 完整提交 → 页面与服务器 `ALL_PASS`；**整句 L01 uncertain + 全部术语 pass → `READY_TO_APPLY`（断言页面不是 ALL_PASS，服务器一致，results 中确为 line uncertain + 术语全 pass）**；术语 T-001 uncertain（其余 pass）→ `READY_TO_APPLY`；整句 L02 issue → `REVIEW_REQUIRED`；术语 T-010 issue → `REVIEW_REQUIRED`；全部判定但取消全局确认/未完整提交 → `DRAFT`，部分保存后服务器也 `DRAFT`；重新勾选未完整提交仍 `DRAFT`；再次完整提交 `ALL_PASS`；动态 manifest（+1 术语/位置）显示 15 术语 / 18 位置且进度 `0/18`；篡改 manifest 哈希 → 页面与服务器 `STALE_AUDIO`；全程 0 个 pageerror。

## 5. 统一 ZIP 验证模块 `tools/release_zip.py`

- 唯一 ZIP 契约：9 个成员（`README.txt`、`vanadium-frontier-animation.mp4`、`.srt`、`index.html`、`REFERENCES.txt`、`CLASSROOM-HANDOUT.pdf`、`QUALITY-NOTES.txt`、`audio/vanadium_voiceover_48k_mono.wav`、`SHA256SUMS.txt`）。
- 先对 ZipInfo 元数据做全部检查（**读取任何成员内容之前**）：CRC 之前拒绝路径穿越 `..`、绝对路径、Windows 盘符、反斜杠、空路径段、目录条目、symlink/非普通文件、重复成员、大小写折叠冲突、根目录外成员、额外/缺失成员、禁止后缀（mp3/py/js/mjs/png/jpg/log/tmp/zip 等）、`.git`/`node_modules`/隐藏文件。
- 布局安全后才在内存中 `zf.read()`：CRC（testzip）、内部 `SHA256SUMS.txt`（格式、重复、越界、缺失、自列、哈希逐项一致）、与源文件哈希一致（`expected_hashes`）、版本一致性（`release.json` 的 version/zip_name/zip_root、实际 ZIP 文件名、根目录、README 与 QUALITY-NOTES 内含版本号）、内容标记（REFERENCES 的 DOI/标题与 `sources.json` 一致、S-004 不得出现、禁用断言；QUALITY-NOTES 含动态计算指标与真实听检状态标记）。
- 无 `extractall()`：`package_release.py` / `check_final_assets.py` / `classroom_preflight.py` 全部改为调用 `validate_release_zip()`；返回结构化 dict（`ok/entries/crc_ok/paths_safe/duplicates/missing/extra/hash_errors/forbidden_entries/sums_ok/errors`）。
- 提供 `atomic_write_text()`（唯一临时文件 + fsync + os.replace）供 manifest 与 release.json 复用。

## 6. `package_release.py` 事务安全修复

- 顺序：读取 release.json/sources/pron/timeline/pacing → 收集载荷并预检 arcname → `build_candidate()` 在正式输出目录用 `tempfile.mkstemp` 创建**唯一候选 ZIP**（同文件系统）→ `release_zip.validate_release_zip()` 完整验证候选（结构/路径/CRC/内部 SHA256SUMS/源哈希/版本/README/REFERENCES/QUALITY-NOTES 指标）→ **全部通过才 `os.replace()` 提升** → 再次验证正式 ZIP 与提升前哈希一致。任一失败只删除本次候选，正式 ZIP 不变。
- 已有正式 ZIP 保护：候选与正式 SHA-256 相同 → `NO-OP / IDENTICAL`，成功返回 0，正式文件不动；不同且未指定 `--replace-existing` → **`REFUSE TO OVERWRITE EXISTING RELEASE`** 返回 1，正式文件不动；显式 `--replace-existing` 才替换，且先把旧 ZIP 备份到 `temp/m12-replace-backups/<name>.<sha12>.bak` 并校验备份哈希。
- M12 验证：对真实 v1.0.2 运行 `python tools/package_release.py` → `PASS / NO-OP / IDENTICAL: official ZIP already matches candidate (sha256=d8a001d8…`，**未替换 v1.0.2**。
- 新增 `tests/test_release_transaction.py`（11 项）：临时合成仓库中验证：首次构建通过；重复构建 NO-OP；已有不同内容默认拒绝；`--replace-existing` 备份+替换；失败注入（QUALITY-NOTES 指标错误、版本错误、REFERENCES DOI 变化、候选 CRC 注入损坏、缺成员、SHA256SUMS 全错）均 `FAIL`、正式 ZIP 字节不变、无残留临时文件；并发/连续候选临时文件名唯一。

## 7. `check_final_assets.py` / `classroom_preflight.py` 加固

- `check_final_assets.py`：ZIP 段改为 `release_zip.validate_release_zip()`（不提取、不维护第二套规则）；`dist/SHA256SUMS.txt` **仅在全部检查通过时**用 `atomic_write_text()` 写入（临时文件+fsync+replace），任何错误时不覆盖旧 manifest（调试清单只写 `temp/m12-failed-manifest.txt`）。历史版本 ZIP 哈希校验保留。
- `classroom_preflight.py`：删除 `extractall()` 与临时解压目录，改用 `release_zip.validate_release_zip()`；最终输出完全由 `release_state.derive()` 动态生成。真实输出：
```text
AUTOMATED PREFLIGHT: PASS
RELEASE PACKAGE: v1.0.2
AUDIO HUMAN REVIEW: PENDING
CLASSROOM HARDWARE TEST: PENDING
ORIGINAL SPEECH RATE WARNING: PRESENT
```
- 映射：`ALL_PASS`+`ALL_VERIFIED` → `ALL PASS`；`READY_TO_APPLY` → `ALL REVIEWED - UNCERTAIN (NOT ALL PASS)`；`REVIEW_REQUIRED` → `REVIEW REQUIRED`；`DRAFT` → `PENDING`。课堂状态仅当 `classroom_hardware_test_status=passed` 且 `classroom_hardware_test_record` 文件真实存在时才为 `PASSED`，否则永远 `PENDING`。

## 8. `render-film.mjs` 强制 BT.709 校验（`tools/final_probe_check.mjs`）

- 新增共享校验模块：`PROBE_FIELDS`（含 `color_range/color_space/color_primaries/color_transfer`）、`validateFinalProbe(j, timeline)`、`promoteFinal(tmp, out, probeFn, timeline)`：提升前强制 `h264 / 1920x1080 / 30 fps / yuv420p / color_range=tv / color_space=bt709 / color_primaries=bt709 / color_transfer=bt709 / nb_frames == total_frames / AAC 48 kHz mono / 时长` + faststart（moov<mdat）；任何不符 → 删除候选、非零退出、旧 MP4 不动。
- 发现并修复真实编码缺陷：`libx264` 编码时仅 ffmpeg 的 `-color_primaries/-color_trc` 不会写入 VUI（实测 `color_primaries/transfer=undefined`），已在编码参数加入 `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709`（与颜色选项并列）；最终 mux 仍保留 stream-copy 四项标签。
- 新增 `node tools/test_render_color_metadata.mjs`（18 项 `ok`，输出 `COLOR METADATA TEST: PASS`）：用真实 ffmpeg 生成 1920×1080 超小测试视频：四标签正确通过；缺 primaries 失败；缺 transfer 失败；range=pc 失败；缺帧数不匹配失败；每种失败候选被 `promoteFinal` 拒绝、候选删除、sentinel 正式 MP4 字节不变；mux 失败（候选缺失/probe 报错）拒绝且正式文件不变；合格候选成功替换。**未重新渲染正式 86.5 s 动画**。

## 9. `release.json` 原子更新与状态边界

- `release_state.write_release_json()`：候选 JSON 序列化 → `json.loads` 复解析 → 校验必需键（`release_version/zip_name/zip_path/release_status/audio_review_status/warnings`）与类型 → `release_zip.atomic_write_text()`（同目录唯一临时文件、flush+fsync、`os.replace`、失败清理临时文件）。`main --apply` 若 `derive()` 存在结构问题则 `NOT WRITTEN` 返回 1，不触碰原文件。
- 状态推导修正：`W2` 分 DRAFT / READY_TO_APPLY(UNCERTAIN) / REVIEW_REQUIRED / ALL_PASS 未 apply；`W6` 仅当四项 BT.709 标签不全时出现；`W7` 需 `passed` + 记录文件存在；`W1` 语速超限保留；`audio_review_status` 仅当 `overall=ALL_PASS` 且 `term_state=ALL_PASS` 才 `ALL_VERIFIED`。
- 新增 `tests/test_release_state_atomic.py`（17 项）：无结果 DRAFT/PENDING；部分结果 DRAFT；全 pass+verified+现场记录 → ALL_VERIFIED / COMPLETE / 无警告；uncertain（整句/术语）→ READY_TO_APPLY 且不验证；issue → REVIEW_REQUIRED；hash 变化 → REVIEW_REQUIRED+stale；色彩缺标签 → W6；色彩正确无 W6；语速超限 → W1；课堂 passed 无记录仍 W7；历史 ZIP 哈希被改 → problem；原子写成功/缺键拒绝/非字符串拒绝/原文件不变；`--apply` 更新成功与有问题拒写；真实仓库状态一致（DRAFT、W1/W2/W7 存在、无 W6、无 problem）。

## 10. `validate_all.py` 更新与 asset-audit 工具限制处理

- 新增纳入：`python tools/classroom_preflight.py`、`node tools/test_audio_review_browser.mjs`、`node tools/test_render_color_metadata.mjs`（unittest 已包含全部新增 Python 测试）。
- 状态词汇统一为 `PASS / WARNING / SKIP / REVIEW REQUIRED / FAIL`；`DRAFT` → WARNING（AUDIO HUMAN REVIEW PENDING）；`READY_TO_APPLY` → WARNING（UNCERTAIN — NOT ALL PASS）；`REVIEW_REQUIRED` → REVIEW REQUIRED；课堂硬件 PENDING → WARNING；技能目录不存在 → SKIP；ZIP/色彩/事务测试失败 → FAIL。
- 查阅技能 `asset-audit.mjs` 源码：**没有 static-only 运行模式**（固定执行静态扫描 + live Chrome 请求检查）。处理：继续静态解析（0 static hit），`asset-live-check.mjs` 为阻断性 live 检查；`asset-audit` 行标 `WARNING` 且在 detail 明确 `KNOWN_TOOL_LIMITATION`（未改 HTML 母版、未加依赖）。

## 11. 新增 / 修改文件清单

- 新增：`tools/release_zip.py`、`tools/final_probe_check.mjs`、`tools/test_audio_review_browser.mjs`、`tools/test_render_color_metadata.mjs`、`tests/test_release_zip.py`、`tests/test_release_transaction.py`、`tests/test_release_state_atomic.py`、`docs/20-human-acceptance-runbook.md`、`docs/21-m12-release-integrity-and-final-handoff-report.md`。
- 修改：`tools/audio-review.html`、`tools/audio_review_lib.py`、`tools/audio_review_server.py`、`tools/check_audio.py`、`tools/release_state.py`、`tools/package_release.py`、`tools/check_final_assets.py`、`tools/classroom_preflight.py`、`tools/render-film.mjs`、`tools/validate_all.py`、`data/release.json`（仅 W7 warning 文案随状态推导更新）、`tests/test_audio_review.py`、`tests/test_audio_review_server.py`、`tests/test_release_assets.py`、`README.md`。

## 12. 新增测试与实际数量

- `python -m unittest discover -s tests -v`：**Ran 124 tests — OK**（M11 的 62 项全部仍通过并更新状态断言；新增/扩充后按文件：
  - `tests/test_audio_review.py` 28（含新增：全部判定未完整提交=DRAFT；整句 uncertain+术语全 pass=READY_TO_APPLY 非 ALL_PASS；完整全 pass 未 apply=ALL_PASS+WARNING；部分进度 DRAFT）
  - `tests/test_audio_review_server.py` 14（部分保存响应 DRAFT；原有安全/并发测试全部保留）
  - `tests/test_handout_evidence.py` 16
  - `tests/test_quality_metrics.py` 3
  - `tests/test_release_assets.py` 5（含真实 v1.0.2 通过 `release_zip`）
  - `tests/test_release_zip.py` 30（合成 ZIP：正常结构；真实 v1.0.2 通过；缺文件；多余；禁止类型；重复；大小写冲突；`..`；绝对路径；Windows 盘符；反斜杠；空段；目录条目；symlink；SHA256SUMS 缺失/缺项/多项/重复/自列/错哈希/格式错误；CRC 损坏；根版本错；README/QN 缺版本；expected hash 不符；metadata zip_name 不符；文件名不符；REFERENCES 内容；不解压验证）
  - `tests/test_release_transaction.py` 11（事务与失败注入回滚）
  - `tests/test_release_state_atomic.py` 17（状态推导与原子写入）
- `node tools/test_audio_review_browser.mjs`：33 项检查通过（`BROWSER TEST: PASS`）。
- `node tools/test_render_color_metadata.mjs`：18 项检查通过（`COLOR METADATA TEST: PASS`）。

## 13. 单独检查命令实际结果

| 命令 | 退出码 | 关键输出 |
|---|---|---|
| `python tools/check_evidence.py` | 0 | PASS |
| `python tools/check_script.py` | 0 | PASS |
| `python tools/check_audio.py` | 0 | PASS；`OVERALL_AUDIO_REVIEW=DRAFT`；WARNING audio human review PENDING |
| `python tools/check_timeline.py` | 0 | PASS |
| `python tools/check_storyboard.py` | 0 | PASS |
| `python tools/check_final_assets.py` | 0 | PASS；zip_entries=9、zip_crc_ok=True、zip_sums_ok=True、mp4_color=tv/bt709/bt709/bt709 |
| `python tools/check_release_state.py` | 0 | PASS；release_status=COMPLETE_WITH_WARNINGS；audio_review_status=PENDING；OVERALL_AUDIO_REVIEW=DRAFT |
| `python tools/classroom_preflight.py` | 0 | AUTOMATED PREFLIGHT: PASS；RELEASE PACKAGE: v1.0.2；AUDIO HUMAN REVIEW: PENDING；CLASSROOM HARDWARE TEST: PENDING；ORIGINAL SPEECH RATE WARNING: PRESENT |

## 14. `validate_all.py` 完整输出

```text
check                                                                   exit  status          detail
--------------------------------------------------------------------------------------------------------------------------------------------
python tools/check_evidence.py                                             0  PASS            PASS
python tools/check_script.py                                               0  PASS            PASS
python tools/check_audio.py                                                0  WARNING         PASS; AUDIO HUMAN REVIEW PENDING (DRAFT; spoken terms not yet human-re
python tools/check_timeline.py                                             0  PASS            PASS
python tools/check_storyboard.py                                           0  PASS            PASS
python tools/check_final_assets.py                                         0  PASS            PASS
python tools/check_release_state.py                                        0  PASS            PASS
python tools/classroom_preflight.py                                        0  WARNING         RELEASE PACKAGE v1.0.2; AUDIO HUMAN REVIEW PENDING; CLASSROOM HARDWARE
python -m unittest discover -s tests                                       0  PASS            OK
node tools/asset-live-check.mjs index.html                                 0  PASS            CLEAN
node tools/test_audio_review_browser.mjs                                   0  PASS            BROWSER TEST: PASS
node tools/test_render_color_metadata.mjs                                  0  PASS            COLOR METADATA TEST: PASS
node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts/layout-check.mjs index.html --every 0.1     0  PASS            CLEAN: no text collisions in 866 sampled frames (every 0.1s).
node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts\asset-audit.mjs (static scan)     0  WARNING         KNOWN_TOOL_LIMITATION: no static-only mode; 0 static hits but its file

TOTAL checks=14 fail=0 skip=0 warning=3
WARNING: python tools/check_audio.py -> PASS; AUDIO HUMAN REVIEW PENDING (DRAFT; spoken terms not yet human-reviewed)
WARNING: python tools/classroom_preflight.py -> RELEASE PACKAGE v1.0.2; AUDIO HUMAN REVIEW PENDING; CLASSROOM HARDWARE TEST PENDING; ORIGINAL SPEECH RATE WARNING PRESENT
WARNING: node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts\asset-audit.mjs (static scan) -> KNOWN_TOOL_LIMITATION: no static-only mode; 0 static hits but its file:// live check mis-flags the page's own request on Windows (live check covered by asset-live-check.mjs)
VALIDATION: PASS (with warnings)
```

## 15. v1.0.2 与历史资产哈希核对（对 `temp/m12-baseline/SHA256SUMS.txt`）

| 文件 | M12 基线 = 结束时 | SHA-256 |
|---|---|---|
| `dist/release/vanadium-frontier-animation-v1.0.0.zip` | 不变 | `03f004e4bfc30cf52f67698a0a2deda9140152330f6108d57f32c5def64ad99b` |
| `dist/release/vanadium-frontier-animation-v1.0.1.zip` | 不变 | `7fdf6089de40abfa3e746bf558b1547b75ff12e9c09a3bd5f1238719c7d94e9f` |
| `dist/release/vanadium-frontier-animation-v1.0.2.zip` | **逐字节不变** | `d8a001d8b788350ed511fb46d3150cea9c39bca069197e1e3417a2f60766b541` |
| `dist/vanadium-frontier-animation.mp4` | 不变（未重新编码） | `ab407f554292e0f047142a2637a9377af1ee4ae8e46a02b9086e1aee4250195d` |
| `index.html` | 不变 | `7f2dce4005171a5b7e16692adc5b68ed0669284eb50084c7c0e6a15ce3c2a827` |
| `dist/audio/vanadium_voiceover_48k_mono.wav` | 不变 | `57b3c352389ddbcd55f2494f95c5ba61aef2304bc71e8bc12f6e82d73605799a` |
| `dist/vanadium-frontier-animation.srt` | 不变 | `0421228b4eddc8e706819d598e4310a79b20ca80e82217d7de76cb9b892d1d91` |
| `data/timeline.json` | 不变 | `43f49f14205d0b77a02f7089a26fabc793818aaf6299ccec94da984e44ad3d0c` |
| `data/storyboard.json` | 不变 | `6008c7a3b9fdedcfd9d5de76479f0264ed047622f8bf7d4857e494345ca5d425` |
| `data/pacing.json` | 不变 | `5e8ccc70dde97279faea2fb3de9bc62685aa1c4669f205156409f086d40c199e` |
| `data/pronunciation.json` | 不变（14 口播 pending / 3 仅显示） | `c9d9a1af…`（见基线） |
| `data/script.json` / `evidence.json` / `sources.json` | 不变 | 见基线 |
| 13 条 `dist/audio/lines/LXX_48k.wav` | 全部不变 | 与 M12 基线逐条一致 |
| `data/release.json` | 更新（仅 `warnings` 中 W7 文案同步状态推导；`release_version` 仍 `v1.0.2`） | 见 `dist/SHA256SUMS.txt` |

- `python tools/package_release.py` 重建候选与正式 v1.0.2 ZIP 逐字节相同 → `NO-OP / IDENTICAL`（未替换）。

## 16. 当前人工听检状态

**AUDIO HUMAN REVIEW PENDING**：`data/pronunciation.json` 中 14 个口播术语仍为 `pending_audio_test` / `human_review_required`；3 个仅显示术语 `not_spoken / not_applicable_display_only`；`reports/audio-review-results.json` 不存在（真实听检未发生）。124 项 Python 测试、33 项浏览器检查、18 项色彩检查均不能替代人耳听辨。

## 17. 当前课堂硬件测试状态

**CLASSROOM HARDWARE TEST PENDING**：`data/release.json` 无 `classroom_hardware_test_record`；真实投影/音响/后排可读性未由用户现场测试。`python tools/classroom_preflight.py` 只输出 `AUTOMATED PREFLIGHT: PASS` 并明确 `CLASSROOM HARDWARE TEST: PENDING`，绝不输出 PASSED。

## 18. W1 原始语速 warning（保留）

- 323 个汉字；原始语音 71.7324 秒（13 句，未变速）；平均 **4.50 字/秒**；L08–L13 六句 4.72–5.05 字/秒超过 4.5 上限；句间停顿合计 13.2 秒；含停顿整体呈现节奏 **3.80 字/秒**。
- M12 未重新生成配音、未付费、未变速（无 `atempo`/拉伸）；句间停顿不改变原始发音速度；W1 保留在 `data/release.json` warnings 与 `check_audio`/`classroom_preflight` 输出中。

## 19. 最终尚待用户完成的事项（真人必需）

| 任务 | 状态 | 操作 |
|---|---|---|
| 人工听检 13 句 + 14 术语（17 位置） | `AUDIO HUMAN REVIEW PENDING` | 按 `docs/20-human-acceptance-runbook.md` 第一阶段：`python tools/audio_review_server.py` → http://127.0.0.1:8765/ → 分批保存/完整提交 → `python tools/apply_audio_review.py` → `--apply` → `python tools/update_release_status.py --apply` → `python tools/validate_all.py` |
| 真实教室投影/音响/后排试播 | `CLASSROOM HARDWARE TEST PENDING` | 按 `docs/16-classroom-rehearsal-checklist.md` 现场完成并填写记录；通过后在 `data/release.json` 写入 `classroom_hardware_test_status=passed` 与 `classroom_hardware_test_record` 文件路径，再运行 `python tools/update_release_status.py --apply` 与 `python tools/classroom_preflight.py` |
| W1 原始语速（如需彻底解决） | 保留 | 只能用户决定付费调速重生成或改写脚本重录并升脚本版本；本阶段不自动处理 |
| 验收后更新发布包（如需要） | 未发生 | 若要把人工通过状态写入正式发布包，另建补丁版本（如 v1.0.3）重新打包，不覆盖 v1.0.2 |

## 20. 最终结论

**M12 ENGINEERING COMPLETE — AUDIO HUMAN REVIEW PENDING / CLASSROOM HARDWARE TEST PENDING**

- 工程：听检页面状态机修复并与后端/服务器/check_audio 统一；ZIP 验证统一为 `tools/release_zip.py`（内存校验、无 extractall、路径安全、内部 SHA256SUMS 严格、版本一致）；`package_release` 事务化（验证通过才提升、默认拒绝覆盖、失败回滚/候选清理）；`check_final_assets` 仅全通过才原子写 manifest；`classroom_preflight` 无解压、动态状态输出；`render-film` 提升前强制 BT.709 四项标签（并修 libx264 VUI 传参）；`release.json` 原子写；124 项 Python 测试 + 33 项浏览器检查 + 18 项色彩检查 + validate_all 全通过（仅 3 条真实 WARNING：人工听检 pending、课堂硬件 pending、skill asset-audit 已知工具限制）。
- 媒体：v1.0.2 及 v1.0.0/v1.0.1 ZIP、MP4、WAV、SRT、HTML、timeline/storyboard/pacing 等全部逐字节未变；未重渲染、未重编码、未重生成配音。
- 人工：人工听检与真实教室测试仍待真人完成；在此之前不得声明音频或课堂通过。
