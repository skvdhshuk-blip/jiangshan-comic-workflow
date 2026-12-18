# 流水线详解 · 从小说章节到 135 页漫画

本仓库是《江山坤舆复》第一卷《皮岛起家》漫画的完整生产工程：33 章、135 页，全部基于
[夜秣漫画生成器](../skills/yemo-comic-generator/) 的「文字模式 C · 图字分离」路线。

核心思路一句话：

> **画面不带字，中文交给代码。** 模型只负责画 1088×1536 的无字漫画页；台词、旁白、气泡、页脚由脚本按「气泡表」精确排版叠加，改字不用重画，零错字。

---

## 1. 全流程总览

```
原著章节
  │
  ▼
① 设定与锚定（一次性）  docs/style-guide.md · character-anchors.md · scene-props.md · characters-anchors-en.md
  │
  ▼
② 分镜 story JSON（每章 1 份）   volume1/story/chNN.json   ◄── docs/story-json-guide.md
  │      每章 3 页正文；每页 3–4 格 + 3–4 个气泡；锚定句逐字复制
  ▼
③ 自动校验   pipeline/validate_story.py
  │      结构 / 提示词规则 / 气泡几何（越界·压脸·尾巴·重叠·读序）/ 文案行宽
  ▼
④ 生成页面工程文件   pipeline/build_pages.py
  │      volume1/<章>/分镜脚本.md
  │      volume1/<章>/页-01..03/prompt.txt
  │      volume1/<章>/页-01..03/气泡表.json
  ▼
⑤ 生图   pipeline/strata_image.py（或 run_batch.py 批量）
  │      整页无字：volume1/<章>/页-0X/无字页.png（1088×1536，seed = 章号×100 + 页码）
  ▼
⑥ 叠字   skills/yemo-comic-generator/scripts/lettering.py
  │      无字页 + 气泡表.json → 成品页.png（1088×1536，中文气泡/旁白）
  ▼
⑦ 页脚   pipeline/add_footer.py
  │      成品页.png → 1088×1582（底部 +46px 纸色条：左《书名》·章名 / 右卷名；扉页不加）
  ▼
⑧ 质检   pipeline/make_qc.py · make_sheets.py · scan_bubbles.py + 人工目检
  │      自动校验 + 联页缩略图目检 + 原尺寸抽检 + 空泡专项（四轮修复）
  ▼
⑨ 卷首与合成   pipeline/make_front.py（目录 2 页） → pipeline/make_pdf.py
         卷首 3 + 各章扉页 33 + 正文 99 = 135 页 PDF
```

> 各章扉页（P00）由 `skills/yemo-comic-generator/scripts/make_title.py` 生成，纯排版、不用生图；
> 卷首封面与目录同为 1088×1536 纸色版式，其中目录 2 页由 `make_front.py` 生成（封面见 `preview/01-cover.jpg`）。

---

## 2. 目录与数据约定

| 路径 | 内容 | 是否入库 |
|---|---|---|
| `docs/` | 画风指南、角色/场景锚定、分镜 JSON 写作规范、本文件 | ✅ |
| `pipeline/` | 全部脚本与脚本索引 | ✅ |
| `volume1/catalog.json` | 33 章清单（no / folder / title / 行号范围） | ✅ |
| `volume1/story/ch02..ch33.json` | 32 章分镜源数据（第一章为手工样板章，无 story JSON） | ✅ |
| `volume1/<章>/分镜脚本.md` | 每章完整分镜文档（面板描述、整页提示词、气泡表坐标） | ✅ |
| `volume1/<章>/页-0X/prompt.txt` | 整页英文提示词 | ✅ |
| `volume1/<章>/页-0X/气泡表.json` | 叠字输入（气泡槽位、字号、台词、`bare_box` 等） | ✅ |
| `volume1/质检汇总.md`、`目检记录.md`、`第一章-风起云涌/质检卡.md` | 质检记录 | ✅ |
| `volume1/<章>/页-0X/无字页.png`、`成品页.png` 等 | 生成的大图与运行产物 | ❌（.gitignore / 体积原因） |
| `skills/yemo-comic-generator/` | 夜秣漫画生成器 v2.2.0（MIT，原样收录） | ✅ |
| `preview/` | 9 张精选预览 JPG（750–900px 宽） | ✅ |
| 小说原文、135 页成品 PDF、封面原件、系统字体 | — | ❌ |

**路径可迁移**：所有脚本以仓库根目录为基准，用环境变量可改路径（见 `pipeline/README.md`）：
`COMIC_VOLUME_DIR`、`COMIC_STORY_DIR`、`COMIC_CATALOG`、`COMIC_SKILLS_DIR`、`COMIC_RUN_DIR`、`COMIC_FONT`、`COMIC_SONGTI`。

---

## 3. 各阶段说明

### 3.1 设定与锚定（一致性）

- `docs/style-guide.md`：**唯一画风事实源**。新国风墨线战争连环画：细黑墨线 + 顿挫线宽、低饱和青灰冷调 + 琥珀火光、节制朱红、纸纹颗粒；Q 版开关取「乙 · 纯漫画版」（无二头身）。
- `docs/character-anchors.md` / `docs/characters-anchors-en.md`：每个角色的「脸三特征 + 发型 + 服装 + 武器」英文锚定句，分镜 `desc` 里**整句逐字复制**。
- `docs/scene-props.md`：皮岛、旅顺、王京、盛京、战船、火炮、红旗等的固定写法。
- 禁字令贯穿提示词与分镜：纯色无字旗、刀身无铭文、画面无题字落款、无气泡无文字。

### 3.2 分镜 story JSON

- 每章 3 页 (`P01`–`P03`)，每页 3–4 格；
- 每格 `desc` 为 350–1100 字符英文描述：景别、构图、人物（锚定句）、动作三时态、表情、服装武器状态、光源、背景，最后留出气泡专用空白区（`Leave ...`）；
- 每页 3–4 个气泡：`caption` 旁白（≤48 字，21px）、`round` 对白（≤26 字，26px）、`shout` 喊话（短，30px）；`text` 中用显式 `\n` 断行；
- 对白气泡带 `face`（说话人脸框，0–1 分数）与 `tail_to`（尾尖指向）；旁白气泡用固定 `slot` 槽位；
- 完整字段与写作规范见 [`docs/story-json-guide.md`](story-json-guide.md)。

### 3.3 自动校验

```bash
python3 pipeline/validate_story.py volume1/story/ch02.json
```

校验三层：结构（必需字段/页数/格数）、提示词（英文、锚定句、无中文、无气泡要求、3–4 格版式句）、
离线排版模拟（用 `lettering` 的排版引擎在内存里排一遍气泡，检查越界 / 压脸 / 尾巴穿物 / 互相重叠 / 相邻跳读 / 文案行宽）。
仓库内 32 份 story JSON 全部 `0 error / 0 warning`。

### 3.4 生成页面工程文件

```bash
python3 pipeline/build_pages.py --chapters 2-33   # 或 --all；--simulate 只模拟不写文件
```

对每章输出：
- `volume1/<章>/页-01..03/prompt.txt`（整页提示词，平均约 4400 字符）
- `volume1/<章>/页-01..03/气泡表.json`（叠字规格）
- `volume1/<章>/分镜脚本.md`（人读版分镜文档：页清单 + 逐页面板/气泡表/提示词/气泡表坐标 + 复现命令）

> 仓库入库的 99 份 `prompt.txt` / `气泡表.json` 就是用本脚本从当前 story JSON 生成的；
> 回归测试中在临时目录重跑 `--all`，生成结果与入库文件**逐字节一致**。

### 3.5 生图

- 默认使用 Strata 图像服务（Qwen-Image-2.1-Turbo），接口为 `POST {base_url}/v1/images/generations`，`response_format=b64_json`；
- 配置：`~/.config/strata-image.json`（`base_url` + `api_key`，不入库，示例见 `pipeline/strata-image.example.json`）；
  服务在远端时用 `pipeline/ensure_tunnel.sh` 建 SSH 本地端口转发（主机信息全部走环境变量）；
- 尺寸必须是 32 的倍数且 256–2048 之间：正文/封面/目录 1088×1536，扉页 1088×1536；
- seed 规则 `章号×100 + 页码`（第一章 101–103、第二章 201–203……）；断点续跑靠 `build/run/queue_state.json`；
- 也可以用任意其它文生图模型：把 `prompt.txt` 作为提示词，直接生成 1088×1536 的无字页即可，后续叠字与质检完全一致。

### 3.6 图字分离叠字

```bash
cd volume1/第二章-血与火的抉择/页-01
python3 ../../../skills/yemo-comic-generator/scripts/lettering.py \
  --page 无字页.png --spec 气泡表.json --out 成品页.png
```

- 字体：`/System/Library/Fonts/Hiragino Sans GB.ttc`（macOS 系统自带；可用 `COMIC_FONT` 覆盖）；
- 字号层级：旁白 21px < 对白 26px < 喊话 30px；装不下时按框宽 0.84 折行、0.86 宽 / 0.80 高判定逐级降到 20px；
- `bare_box`：模型已经画好气泡/旁白框时，用 0–1 分数框直接把字排进模型的气泡里（空泡修复的核心机制，见 §4）；
- 输出 `成品页.report.json`：`ok`、`warnings`、每个气泡的 `box`/`font_size`，供 `make_qc.py` 校验。

### 3.7 页脚

```bash
python3 ../../../pipeline/add_footer.py --in 成品页.png --out 成品页.png \
  --chapter "第二章 血与火的抉择" --right "第一卷 · 皮岛起家"
```

- 底部追加 46px 纸色条（`#F4EFE4`），左「《江山坤舆复》· 第X章 章名」，右「第一卷 · 皮岛起家」；
- 成品页 1088×1582；扉页不加页脚、不加书名（只保留章号、章名、英文行三样）。

### 3.8 质检

详见 `volume1/质检汇总.md`、`volume1/目检记录.md`、`volume1/第一章-风起云涌/质检卡.md`，§4 摘述。

### 3.9 卷首与 PDF 合成

```bash
python3 pipeline/make_front.py          # volume1/00-卷首/目录-1.png、目录-2.png
python3 pipeline/make_pdf.py --out "江山坤舆复-第一卷-皮岛起家.pdf" --chapters 1-33 --quality 86
```

- `make_pdf.py` 是零依赖手写 PDF 1.5 生成器：A4（595×842 pt）竖版居中、每页一张 JPEG（`subsampling=1, optimize`）、
  UTF-16BE 标题元数据、引用表与 trailer 完整；顺序为 卷首封面 → 目录 1–2 → 各章扉页 → 正文；
- 体积经验值：q86 ≈ 38.7 MB（135 页），q78 ≈ 29.3 MB，q76 ≈ 27.3 MB；
  若走飞书 IM 附件（单文件约 30 MB 上限），用 q78 或更低并抽检 21px 最小字号清晰度。

---

## 4. 质检体系与空泡专项

### 4.1 自动校验（`pipeline/make_qc.py` → `volume1/质检汇总.md`）

全量 33 章逐页核对：文件齐全、尺寸（无字页 1088×1536 / 成品页 1088×1582 / 扉页 1088×1536）、
提示词规则、`成品页.report.json` 的 `ok` 与 `warnings`、气泡数、文字占页面积、生图耗时。
本卷结果：**完整成章 33/33，issues 0，lettering warnings 0**；提示词 3304–5644 字（均 4381）；每页 3–4 泡；气泡占页最高 9.51%。

### 4.2 联页目检

`pipeline/make_sheets.py` 生成每张 2 章 8 页的缩略图拼版，逐张过目：缺页、空泡、叠字越框/压边、页脚缺失。
终检另用 6 张 24 格拼版覆盖全部 135 页（记录见 `volume1/目检记录.md`）。

### 4.3 空泡检测与四轮修复（本项目最有价值的经验）

**问题**：模型偶尔会在画面里自绘气泡/白框，但气泡表槽位落在别处 → 成品页出现空泡（或被叠字框压一半）。

**判定**：`scan_bubbles.py` + 白块法：读 `无字页.png` 的 HSV 白区（`V>222 & S<50`）→ 连通块过滤（`area≥1800`、`25≤w,h≤760`、`fill≥0.45`）→ 与 `report.json` 气泡框（外扩 8px）算覆盖率，`cover<0.90` 列为候选 → 成品页裁图人工复核。

**修复**：`bare_box` **就地利用**——把对应台词改为 0–1 分数框，直接排进模型画好的气泡；保留原说话人、文案与读序；旁白类改 21px，对白默认 26px，装不下自动降档到 20px。
- 四轮共修复 **13 + 4 + 16 + 18 页次**（第四轮 ch7 P1、ch26–33 共 18 页 47 条，其中 16 条文案压缩改写、31 条沿用原文）；
- 终检全卷扫描 221 个白块 → 122 个候选，逐一裁图复核均为正常气泡/旁白框/天空/烟雾/月光/窗格/衣料高光，**无遗漏空泡**。

**走过的弯路（已弃用）**：
- `cv2.inpaint` 抹掉空泡再叠字（`fix_blank_bubbles.py`）→ 涂抹痕迹重；
- 强化提示词禁气泡 + 换 seed 重绘（`regen_pages.py`）→ 空泡仍会复发；
- 只按成品页叠字框查重叠会漏掉被旁白框遮一半的空泡 → 改用「无字页白块 + report 覆盖率」。

### 4.4 八项质检卡

第一章保留完整的八项质检卡（`volume1/第一章-风起云涌/质检卡.md`）：八维度 × 三倍率（25%/100%/200%）、裸读记录、待修与复检。
卡内 4 项 minor 待修如实记 `fail`（P01 火炮归属与薄冰未表现、P02/P03 护手不一致、P03 战袍血渍不连续），需整页重抽，本轮不改图。
第 2–33 章采用卷级质检（自动校验 + 联页目检 + 原尺寸抽检 + 空泡专项），未逐章单写八项质检卡。

---

## 5. 常用命令速查

```bash
# 校验（单章 / 全部）
python3 pipeline/validate_story.py volume1/story/ch02.json
for f in volume1/story/ch*.json; do python3 pipeline/validate_story.py "$f" >/dev/null || echo "FAIL $f"; done

# 模拟 build_pages（不写文件）
python3 pipeline/build_pages.py --chapters 2,26 --simulate

# 重现空泡修复（只模拟，不写回）
python3 pipeline/apply_r4.py --sim

# 缩略图
python3 pipeline/make_sheets.py --chapters 1-33 --out /tmp/vol1_sheets

# 自动质检汇总
python3 pipeline/make_qc.py

# 合成 PDF（默认卷目录 volume1/；首页封面与目录取自 volume1/00-卷首/）
python3 pipeline/make_pdf.py --out /tmp/preview.pdf --chapters 1 --test 5 --quality 80
```

`pipeline/` 更多脚本（生图、批量队列、值守、空泡扫描等）见 [`pipeline/README.md`](../pipeline/README.md)。

---

## 6. 可移植性与注意事项

- **字体**：默认 macOS 系统字体（Hiragino Sans GB / Songti），不随仓库分发；非 macOS 平台请用 `COMIC_FONT` / `COMIC_SONGTI` 指定本机字体（或改 `气泡表.json` 中的 `font` 字段）。
- **Python**：macOS 上建议用 `/usr/bin/python3`（实测 Pillow 11.3、numpy 2.0、opencv-python 5.0）；依赖见 `requirements.txt`。
- **生图服务**：`strata_image.py` 需要 `~/.config/strata-image.json`；公开仓库不含 API Key、内网 IP、SSH 主机信息。若用其它文生图模型，只需生成同尺寸的无字页。
- **图片产物不入库**：`volume1/` 下只保留 `prompt.txt` / `气泡表.json` / `分镜脚本.md` 等小文件；`无字页.png` / `成品页.png` / PDF 被 `.gitignore` 排除。
- **换一卷小说**：替换 `volume1/catalog.json`、`volume1/story/` 与 `docs/` 的锚定表即可复用整套脚本（`patch_bubbles.py` / `apply_r4.py` 的数据表是本卷专用，新卷可清空重录）。
