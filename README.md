# 《江山坤舆复》漫画工作流 · Jiangshan Comic Workflow

把长篇小说《江山坤舆复》第一卷《皮岛起家》做成 **33 章 · 135 页** 漫画的全套工程文件、脚本、Markdown 文档与 skill。
基于 [夜秣漫画生成器](skills/yemo-comic-generator/) 的 **「文字模式 C · 图字分离」** 路线：模型只画无字整页，中文气泡、旁白、页脚全部由脚本精确排版叠加——零错字、改台词不用重画。

<p align="center">
  <img src="preview/01-cover.jpg" width="380" alt="《江山坤舆复》第一卷《皮岛起家》封面">
</p>

<table>
  <tr>
    <td align="center"><img src="preview/03-ch01-p01.jpg" width="255" alt="第一章 P1"><br><sub>第一章 风起云涌 · P1</sub></td>
    <td align="center"><img src="preview/04-ch01-p02.jpg" width="255" alt="第一章 P2"><br><sub>第一章 风起云涌 · P2</sub></td>
    <td align="center"><img src="preview/05-ch01-p03.jpg" width="255" alt="第一章 P3"><br><sub>第一章 风起云涌 · P3</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="preview/06-ch07-p01.jpg" width="255" alt="第七章 P1"><br><sub>第七章 破敌新策 · P1</sub></td>
    <td align="center"><img src="preview/07-ch26-p01.jpg" width="255" alt="第二十六章 P1"><br><sub>第二十六章 议攻旅顺 · P1</sub></td>
    <td align="center"><img src="preview/08-ch31-p01.jpg" width="255" alt="第三十一章 P1"><br><sub>第三十一章 明夜劫旅 · P1</sub></td>
  </tr>
</table>

> 画风：**新国风墨线战争连环画**（Q 版开关：乙 · 纯漫画版）；读序：国漫，左→右、上→下；页规格：无字页 1088×1536，成品页 1088×1582（+46px 页脚），扉页 1088×1536 无页脚。

## 成果一览

| 项目 | 数字 |
|---|---|
| 卷 | 第一卷《皮岛起家》 |
| 章 | 33 章（每章 1 扉页 + 3 正文） |
| 总页数 | **135 页** = 卷首封面 1 + 目录 2 + 33 章 × 4 |
| 分镜源数据 | 32 份 story JSON（第 2–33 章；第 1 章为手工样板章）+ 第 1 章分镜脚本 |
| 页面工程文件 | 99 份 `prompt.txt` + 99 份 `气泡表.json` + 33 份 `分镜脚本.md` |
| 自动质检 | 33/33 章完整，`issues = 0`，`lettering warnings = 0` |
| 提示词规模 | 3304–5644 字符/页（均 4381） |
| 气泡密度 | 每页 3–4 个；气泡占页面积最高 9.51%（上限 38%） |
| 空泡修复 | 四轮 13 + 4 + 16 + 18 页次；终检 221 个白块 → 122 个候选逐一复核，无遗漏空泡 |

## 工作流

```text
原著章节
  → ① 设定/锚定（docs/：画风指南、角色锚定、场景道具）
  → ② 分镜 story JSON（volume1/story/chNN.json）
  → ③ validate_story.py 自动校验（结构 + 提示词 + 气泡几何 + 文案行宽）
  → ④ build_pages.py 生成 prompt.txt / 气泡表.json / 分镜脚本.md
  → ⑤ strata_image.py 生图（1088×1536 无字整页，seed = 章号×100 + 页码）
  → ⑥ lettering.py 叠字（无字页 + 气泡表 → 成品页）
  → ⑦ add_footer.py 加 46px 页脚（成品页 1088×1582）
  → ⑧ 质检（make_qc / make_sheets / scan_bubbles + 人工目检）
  → ⑨ make_front.py 卷首目录 → make_pdf.py 合成 135 页 A4 PDF
```

完整说明见 **[docs/pipeline.md](docs/pipeline.md)**；脚本清单见 **[pipeline/README.md](pipeline/README.md)**。

## 仓库结构

```text
.
├── README.md                 # 本文件
├── LICENSE                   # MIT（本项目；skills/ 另有原技能许可）
├── requirements.txt          # pillow / numpy / opencv-python
├── docs/
│   ├── pipeline.md           # 流水线详解（阶段、数据约定、质检、经验）
│   ├── story-json-guide.md   # 分镜 story JSON 写作规范（供子代理/写作者）
│   ├── style-guide.md        # 画风指南（唯一画风事实源）
│   ├── character-anchors.md  # 角色锚定（中文设定 + 表情/体型/武器）
│   ├── characters-anchors-en.md  # 角色/场景英文锚定速查（分镜逐字引用）
│   └── scene-props.md        # 场景与道具锚定
├── pipeline/                 # 脚本（全部相对仓库根路径，支持环境变量覆盖）
│   ├── common.py             # 公共模块：提示词/气泡表/排版模拟/校验
│   ├── validate_story.py     # 分镜 JSON 校验
│   ├── build_pages.py        # 生成每页 prompt.txt / 气泡表.json / 分镜脚本.md
│   ├── strata_image.py       # 生图客户端（Strata / 兼容接口）
│   ├── run_batch.py          # 批量生图→叠字→页脚队列（断点续跑）
│   ├── add_footer.py         # 46px 页脚
│   ├── make_front.py         # 卷首目录 2 页
│   ├── make_pdf.py           # 手写 PDF 1.5 合成器（A4、JPEG 重编码）
│   ├── make_qc.py            # 自动质检汇总
│   ├── make_sheets.py        # 联页缩略图
│   ├── scan_bubbles.py       # 空泡候选扫描
│   ├── patch_bubbles.py      # 空泡修复第 1–3 轮（bare_box 数据表）
│   ├── apply_r4.py           # 空泡修复第 4 轮（ch7 P1、ch26–33）
│   ├── fix_blank_bubbles.py  # 历史：inpaint 修补（已弃用）
│   ├── regen_pages.py        # 历史：换 seed 重绘（已弃用）
│   ├── auto_build.py|.sh     # 监听 story 变更自动 build_pages
│   ├── run_loop.sh           # 循环消费生图队列
│   ├── ensure_tunnel.sh      # SSH 端口转发（环境变量配置，无硬编码主机）
│   ├── strata-image.example.json
│   ├── README.md             # 脚本索引 + 环境变量
│   └── legacy/               # 第一章早期逐格拼版原型
├── volume1/
│   ├── catalog.json          # 33 章清单（no/folder/title/原著行号）
│   ├── story/ch02..ch33.json # 32 份分镜源数据（96 页）
│   ├── 第一章-风起云涌/       # 手工样板章：分镜脚本 + 质检卡 + 3 页 prompt/气泡表
│   ├── 第二章-血与火的抉择/   # 分镜脚本 + 页-01..03/{prompt.txt,气泡表.json}
│   ├── ...（其余 31 章同）
│   ├── 质检汇总.md            # make_qc.py 生成的全卷自动质检明细
│   └── 目检记录.md            # 联页目检、空泡四轮修复、终检复扫记录
├── skills/
│   └── yemo-comic-generator/ # 夜秣漫画生成器 v2.2.0（MIT，原样收录）
└── preview/                  # 9 张精选预览 JPG（封面、目录、7 张章节样页）
```

## 快速开始

**环境**：macOS（默认取系统字体 Hiragino Sans GB / Songti，可用 `COMIC_FONT` / `COMIC_SONGTI` 覆盖）+ Python 3.10+。

```bash
pip install -r requirements.txt

# 1) 校验任一章分镜（仓库内 32 份均为 0 error / 0 warning）
python3 pipeline/validate_story.py volume1/story/ch02.json

# 2) 从 story JSON 生成 prompt.txt / 气泡表.json / 分镜脚本.md（--simulate 不写文件）
python3 pipeline/build_pages.py --chapters 2 --simulate

# 3) 生图（需 ~/.config/strata-image.json 指向一个 Strata 兼容服务；也可以把 prompt.txt 丢给任意文生图模型）
python3 pipeline/strata_image.py --prompt-file prompt.txt --size 1088x1536 --seed 201 --out 无字页.png

# 4) 叠字 + 页脚（在 volume1/<章>/页-01 目录下）
python3 ../../../skills/yemo-comic-generator/scripts/lettering.py --page 无字页.png --spec 气泡表.json --out 成品页.png
python3 ../../../pipeline/add_footer.py --in 成品页.png --out 成品页.png --chapter "第二章 血与火的抉择" --right "第一卷 · 皮岛起家"

# 5) 质检与合成 PDF
python3 pipeline/make_qc.py
python3 pipeline/make_pdf.py --out "江山坤舆复-第一卷-皮岛起家.pdf" --chapters 1-33 --quality 86
```

`strata_image.py` 的配置示例见 `pipeline/strata-image.example.json`；远端服务需建隧道时看 `pipeline/ensure_tunnel.sh` 顶部说明。
图片产物（无字页/成品页/PDF）不入库，`volume1/` 只保留文本工程文件；想在本地复现整卷，按上述步骤 + `run_batch.py` 批量跑即可。

## 核心方法

- **图字分离**：整页无字生图 → `气泡表.json` 描述气泡槽位/字号/台词 → `lettering.py` 叠字。文字为代码排版，笔画 100% 正确，改台词只重排不重画。
- **锚定句逐字复制**：角色/场景英文锚定句写在 `docs/characters-anchors-en.md`，分镜 `desc` 中整句复制，保证 33 章人物脸、服、武器一致。
- **禁字令**：提示词明确要求纯色无字旗、刀身无铭文、无题字落款、不画气泡与文字；所有文字层后加。
- **字号层级**：旁白 21px < 对白 26px < 喊话 30px；断行一律显式 `\n`；装不下自动按框降档至 20px。
- **空泡就地利用（`bare_box`）**：模型自绘的气泡不浪费、不 inpaint、不重绘——把对应台词改成 0–1 分数框直接排进去；四轮修复把全卷空泡清零（详见 `docs/pipeline.md` §4.3 与 `volume1/目检记录.md`）。
- **质检三道闸**：`make_qc.py` 自动校验（文件/尺寸/提示词/report/气泡统计）→ `make_sheets.py` 联页缩略图全量目检 → `scan_bubbles.py` + 白块覆盖率专项，终检 122 个候选逐一人工复核。

## 质检记录

- [volume1/质检汇总.md](volume1/质检汇总.md) — 33 章逐页自动校验明细（完整成章 33/33，issues=0，warnings=0）
- [volume1/目检记录.md](volume1/目检记录.md) — 联页目检、四轮空泡修复清单、终检复扫、八项质检卡说明
- [volume1/第一章-风起云涌/质检卡.md](volume1/第一章-风起云涌/质检卡.md) — 第一章完整八项质检卡（P00–P03）
- [skills/yemo-comic-generator/references/](skills/yemo-comic-generator/references/) — 八项质检卡规范、读序与气泡规则、一致性硬档等原始规范

如实记录的范围：第一章有独立八项质检卡，卡内 4 项 minor 待修（P01 火炮归属/薄冰未表现、P02–P03 护手不一致、P03 血渍不连续）保留为 `fail` 未改图；第 2–33 章做的是卷级质检（自动校验 + 联页目检 + 原尺寸抽检 + 空泡专项），未逐章单写八项质检卡。

## 收录与不收录

**收录**：全部流水线脚本、设定/锚定/规范文档、33 章分镜源数据与分镜脚本、99 页 prompt 与气泡表、质检记录、完整 yemo-comic-generator skill、9 张压缩预览图。
**不收录**：小说原文、135 页成品 PNG、合成 PDF、封面原件、API Key / 隧道主机配置、系统字体、运行日志与备份（体积、隐私与版权原因）。

## 许可与致谢

- 本项目脚本与文档：[MIT](LICENSE) © 2026 skwang-uk
- 内置技能 `skills/yemo-comic-generator/`：**夜秣漫画生成器 v2.2.0**，[MIT](skills/yemo-comic-generator/LICENSE) © 2026 夜秣，原样收录以保持流水线可复现（第三方声明见 [NOTICE](NOTICE)）。

---

<sub>**English (short)** — A complete, reproducible production pipeline for *Jiangshan Kunyu Fu* Vol. 1 (*Rise of Pi Island*): 33 chapters / 135 pages of Chinese historical manhua, built on the `yemo-comic-generator` skill with a **text-free image + code-driven lettering** workflow. This repo bundles the pipeline scripts (`pipeline/`), story JSONs / prompts / bubble specs / storyboard docs (`volume1/`), style & QC docs (`docs/`), the bundled skill (`skills/yemo-comic-generator/`) and a few preview images. Scripts use repo-relative paths configurable via environment variables. MIT licensed (bundled skill under its own MIT license).</sub>
