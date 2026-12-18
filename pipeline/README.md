# pipeline · 脚本清单

所有脚本均以**仓库根目录为基准**、通过相对路径定位文件；默认卷目录为 `volume1/`，默认技能目录为 `skills/`。
需要更换数据目录时用环境变量（见下表），不改代码。

> macOS 上建议用系统自带 `/usr/bin/python3`（本项目实测：Python 3.13、Pillow 11.3、numpy 2.0、opencv-python 5.0）；
> 字体默认取 macOS 系统字体 Hiragino Sans GB / Songti，可用 `COMIC_FONT` / `COMIC_SONGTI` 覆盖。

## 环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `COMIC_VOLUME_DIR` | `<repo>/volume1` | 卷目录：`catalog.json`、`story/`、各章页面目录与产物 |
| `COMIC_STORY_DIR` | `<VOL>/story` | 分镜 JSON 目录 |
| `COMIC_CATALOG` | `<VOL>/catalog.json` | 章节清单 |
| `COMIC_SKILLS_DIR` | `<repo>/skills` | 存放 `yemo-comic-generator/` 的父目录；找不到时会回退到 `~/.agents/skills` |
| `COMIC_RUN_DIR` | `<repo>/build/run` | 队列状态、日志、`.built`、`STOP` |
| `COMIC_FONT` | `/System/Library/Fonts/Hiragino Sans GB.ttc` | 叠字主字体（也用于 sheet 标签） |
| `COMIC_SONGTI` | `/System/Library/Fonts/Supplemental/Songti.ttc` | 页脚 / 目录 / 扉页宋体 |

## 核心流程脚本

| 脚本 | 作用 | 典型命令 |
|---|---|---|
| `common.py` | 公共模块：路径、提示词拼装、气泡表生成、离线排版模拟、story 校验、槽位优化 | 被其它脚本 `import` |
| `validate_story.py` | 校验 story JSON（结构 + 提示词规则 + 几何/文案警告） | `python3 pipeline/validate_story.py volume1/story/ch02.json` |
| `build_pages.py` | 从 `story/chNN.json` 生成 `prompt.txt`、`气泡表.json`、`分镜脚本.md` | `python3 pipeline/build_pages.py --chapters 2-33` / `--all` / `--simulate` |
| `strata_image.py` | 生图客户端：读 `~/.config/strata-image.json`，调 `/v1/images/generations` | `python3 pipeline/strata_image.py --prompt-file prompt.txt --size 1088x1536 --seed 101 --out 无字页.png` |
| `run_batch.py` | 批量队列：生图 → `lettering.py` → 页脚，断点续跑（状态写 `build/run/`） | `python3 pipeline/run_batch.py --chapters 2-33 --only-missing` |
| `add_footer.py` | 在成品页底部追加 46px 纸色页脚（左书名·章名 / 右卷名） | `python3 pipeline/add_footer.py --in 成品页.png --out 成品页.png --chapter "第一章 风起云涌" --right "第一卷 · 皮岛起家"` |
| `make_front.py` | 生成卷首 `目录-1.png` / `目录-2.png`（1088×1536） | `python3 pipeline/make_front.py` |
| `make_pdf.py` | 把卷首 + 各章扉页 + 正文成品页合成为 A4 竖版 PDF（JPEG 重编码） | `python3 pipeline/make_pdf.py --out "江山坤舆复-第一卷-皮岛起家.pdf" --chapters 1-33 --quality 86` |
| `make_qc.py` | 自动质检：文件/尺寸/提示词规则/report/气泡统计 → `volume1/质检汇总.md` | `python3 pipeline/make_qc.py` |
| `make_sheets.py` | 联页缩略图（4 列 × 2 行 / 张），用于逐项目检 | `python3 pipeline/make_sheets.py --chapters 1-33 --out /tmp/vol1_sheets` |

## 空泡修复 / 专项脚本

| 脚本 | 作用 |
|---|---|
| `scan_bubbles.py` | 扫描成品页中「气泡表之外的大块纯白区域」，列出疑似模型自绘空泡；`--montage` 可输出裁图拼版 |
| `patch_bubbles.py` | 空泡修复第 1–3 轮：按数据表把台词改为 `bare_box`（就地排进模型气泡）；`--apply` / `--check` |
| `apply_r4.py` | 空泡修复第 4 轮（ch7 P1、ch26–33 共 47 条）；`--sim` 仅模拟，`--apply` 写回 story JSON |
| `fix_blank_bubbles.py` | 历史尝试：用 `cv2.inpaint` 抹掉空泡后重新叠字（**已弃用**，涂抹痕迹重，仅存档） |
| `regen_pages.py` | 历史尝试：换 seed 重绘 + 强化「不画气泡」提示词（**已弃用**，空泡仍会复发，仅存档） |

## 循环值守脚本

| 脚本 | 作用 |
|---|---|
| `auto_build.py` / `auto_build.sh` | 监听 `story/` 变化，自动对通过校验的新章执行 `build_pages.py` |
| `run_loop.sh` | 循环执行 `run_batch.py --all`，不断消费队列 |
| `ensure_tunnel.sh` | 远端生图时建立 SSH 本地端口转发（需设 `STRATA_SSH_HOST` 等变量，顶部有说明） |

停止值守：在 `build/run/` 下放一个 `STOP` 文件（`touch build/run/STOP`）。

## legacy/

| 脚本 | 说明 |
|---|---|
| `legacy/gen_comic.py` | 第一章最早尝试：逐格生成 6 个分格 |
| `legacy/compose_comic.py` | 把 6 个分格用 PIL 拼成整页、叠文字（第一章旧版-分格拼版） |

正文最终采用「整页直出 + 图字分离」，legacy 脚本仅作历史参考。
