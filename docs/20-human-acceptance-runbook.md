# 真人验收 Runbook（人工听检 → 真实教室试播 → 发布状态）

> 本文件是项目最后的人工操作入口。程序无法替代人耳听辨与真实教室现场测试：
> 自动测试、浏览器播放到 `ended`、headless Chrome 都不能证明「人听清了」或「后排听得清」。
> 在真人完成之前，状态必须保持 **`AUDIO HUMAN REVIEW PENDING` / `CLASSROOM HARDWARE TEST PENDING`**。
>
> 当前正式版本：**v1.0.2**（`data/release.json` 为唯一版本源）。项目根目录：仓库根（本文件相对路径均从仓库根起）。

---

## 第一阶段：人工音频听检（必需，人工）

### 1. 启动本地听检工作台

```bash
python tools/audio_review_server.py
```

用 Chrome / Edge 打开：

```text
http://127.0.0.1:8765/
```

- 只监听本机 `127.0.0.1`，不对外网开放；不要用其他地址访问。
- 结果写入 `reports/audio-review-results.json`（已被 `.gitignore` 忽略，**不要提交**，不要在备注里写不希望公开的信息）。
- 听检人姓名可不填；工具不会自动编造姓名。

### 2. 听检规则（逐项）

必须完成：

- **13 句整句音频质量判定**（通过 / 有问题 / 不确定 / 未检）：是否有截断、爆音、异常停顿、混入噪声等；
- **14 个口播术语、17 个实际发音位置**的逐位置判定（术语表见表头与表格）；
- 同一术语在多句出现时（如 Nafion 212 在 L10/L11、Å 在 L07/L08）**每个位置分别检查**；
- 实际听检时：
  - 音频必须**完整播放到结束**（`played_to_end` 才会计入）；
  - 播放速度固定 **1×**（页面强制，不可调速）；
  - **本人实际听辨**后才勾选“我已实际听过本句”；
  - **不确定就标 uncertain**（uncertain 不是 pass，不会被标成已通过）；
  - **发现真实错误就标 issue**（页面状态会变成 `REVIEW_REQUIRED`，不会被当作通过）；
  - 不要为了让全局显示绿色而乱选 pass。

### 3. 分批保存（可以分多次听）

- 可以听完 L01–L03 后点 **“保存当前进度”**；
- 关闭浏览器、下次重新打开 `http://127.0.0.1:8765/` 仍会从服务器保存的结果恢复（也可点“从服务器重新读取”）；
- 只保存了一部分时状态为 **DRAFT**，所有未判定位置保持 pending；
- 全部 13 句 + 17 个位置都判定、都勾选确认、都已播放到结束，并勾选页面顶部全局确认后，才点
  **“确认全部 13 句并完成听检”**（完整提交）；
- 页面状态含义：
  - `DRAFT`：未完成/未完整提交；
  - `READY_TO_APPLY`：全部已判定并完整提交，但至少有一个 uncertain（无 issue）——**不是通过**；
  - `ALL_PASS`：全部 13 句与 17 个位置均为 pass、无 uncertain、完整提交；
  - `REVIEW_REQUIRED`：任一整句或术语位置为 issue（即使只读结果显示 issue 还未 apply 也会提示）；
  - `STALE_AUDIO`：音频哈希与清单不一致（先查明原因，不要继续保存旧结果）。

### 4. 应用结果（先 dry-run 后 apply）

```bash
python tools/apply_audio_review.py
```

检查 dry-run 输出（逐句/逐位置统计、将写入的计划）确认无误后执行：

```bash
python tools/apply_audio_review.py --apply
```

再同步发布状态并复验：

```bash
python tools/update_release_status.py
python tools/update_release_status.py --apply
python tools/check_audio.py
python tools/check_release_state.py
python tools/validate_all.py
```

说明：

- `apply_audio_review.py` 默认 dry-run；`--apply` 前会把旧 `data/pronunciation.json` 备份到 `temp/m11-backups/`；
- 只有某术语**全部**发音位置均为 pass 才写 `verified_in_audio` / `human_reviewed_pass`；
- 任一位置 issue → `failed_audio_review` / `human_reviewed_issue`；uncertain 或未完成 → 保持 pending；
- 真实听检记录 `reports/audio-review-results.json` 继续被 `.gitignore` 忽略，**不要提交私人备注与听检人信息**。

---

## 第二阶段：真实教室试播（必需，人工）

按 [`docs/16-classroom-rehearsal-checklist.md`](16-classroom-rehearsal-checklist.md) 的清单逐项现场执行（本文件不复抄整份清单）。必须由本人（或现场教师）在真实教室操作并记录：

- 正式 MP4（`dist/vanadium-frontier-animation.mp4`，或解压 `dist/release/vanadium-frontier-animation-v1.0.2.zip` 后的同名文件）；
- 投影仪分辨率与 16:9 全屏比例；
- 声音输出设备与教室音量；
- 后排听感（是否听得清旁白）；
- 画面与旁白同步、字幕（独立 SRT 或讲义）；
- 片尾停止状态（最后一帧停止，不循环）。

现场测试完成后，填写 `docs/16-classroom-rehearsal-checklist.md` 的现场记录表（测试日期、测试环境、投影设备、音响设备、后排声音结果、实际问题、最终结论）。**不能由自动化工具代填。**

电脑端自动预检（不是现场测试）：

```bash
python tools/classroom_preflight.py
```

它只会输出 `AUTOMATED PREFLIGHT: PASS` 与 `CLASSROOM HARDWARE TEST: PENDING`；**自动预检通过 ≠ 真实教室测试通过**。

---

## 第三阶段：真人验收后的发布状态处理

将现场记录保存为仓库内文件（例如 `reports/classroom-hardware-test.md`），再按实际情况更新 `data/release.json`：

### A. 所有听检通过

条件：14 个口播术语全部 `verified_in_audio`、17 个位置与 13 句整句音频质量全部 pass、无 hash 冲突、`apply_audio_review.py --apply` 已执行。

- `python tools/check_audio.py` 会显示 `OVERALL_AUDIO_REVIEW=ALL_PASS`、`TERM_PRONUNCIATION_REVIEW=ALL_PASS`；`release.json` 的 `audio_review_status` 同步为 `ALL_VERIFIED`；
- 如果只改变内部审核元数据、不改正式媒体内容，可继续让媒体保持当前版本；
- 如果希望正式发布包内 `QUALITY-NOTES.txt` 更新为人工通过状态，**创建新的补丁版本**（如 v1.0.3，更新 `data/release_version`/`zip_name`/`zip_root` 后运行 `python tools/package_release.py`），**不要覆盖 v1.0.2**（工具默认拒绝覆盖已有不同内容的 ZIP）。

### B. 出现 uncertain

- uncertain **不是 pass**；
- 保留已检查记录；不得把术语标成 `verified_in_audio`；
- 页面/检查输出会显示 `READY_TO_APPLY`（尚未全部验证）；
- 可再次试听该位置，或请专业人员复核后再给判定。

### C. 出现 issue

- 状态变为 `REVIEW_REQUIRED`；
- **不清空失败记录**，不要为了发布删除 issue；
- 记录具体句号与发音位置（页面的备注可写）；
- **不要自动重新生成整套旁白**；是否重生成某句语音由用户后续决策（仍限原平台/原音色/原模型免费额度，不付费、不改速）。

### D. 真实教室测试通过后

只有在现场记录存在后，才可在 `data/release.json` 写入：

```json
{
  "classroom_hardware_test_status": "passed",
  "classroom_hardware_test_record": "reports/classroom-hardware-test.md"
}
```

（`reports/classroom-hardware-test.md` 是用户填写的现场记录文件，需真实存在；否则 `release_state` 仍报 W7 pending。）

然后运行：

```bash
python tools/update_release_status.py --apply
python tools/check_release_state.py
python tools/validate_all.py
python tools/classroom_preflight.py
```

---

## 状态快查

| 状态 | 来源 | 当前（M12 结束时） |
|---|---|---|
| `AUDIO HUMAN REVIEW` | `check_audio.py` / `classroom_preflight.py` | **PENDING**（14 口播术语均未人工听检） |
| `CLASSROOM HARDWARE TEST` | `release.json` + 现场记录 | **PENDING** |
| W1 原始语速 | `quality_metrics.py`（323 字 / 71.7324 s = 4.50 字/秒；L08–L13 超 4.5） | **PRESENT**（保留，不重生成/不变速/不付费） |
| 正式发布 | `data/release.json` | **v1.0.2** |
