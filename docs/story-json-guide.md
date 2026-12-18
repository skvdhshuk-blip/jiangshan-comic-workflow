# 第一卷《皮岛起家》分镜故事 JSON 写作规范（供分镜编写者 / 子代理使用）

你的任务：把分配到的每一章写成 `volume1/story/chNN.json`（每章 3 页正文，每页 3–4 格）。
只写故事 JSON，**不要**改任何其他文件，不要生图。

## 一、必读文件（先读再写）

1. 本文件 + `docs/characters-anchors-en.md`（角色/场景英文锚定句，必须逐字复制）。
2. 样板：`volume1/story/ch02.json`（第 2 章，已通过校验，照着它的结构、长度、颗粒度写）。
3. 原文：《江山坤舆复》对应章节文本（**本仓库未收录原著全文**；如在自己的项目里使用，按 `volume1/catalog.json` 里该章的 `start_line`–`end_line` 去读你的原著文本）。
4. `volume1/catalog.json`：取你负责各章的 `no`、`folder`、`title` 字段，必须与 catalog 一致。
5. 可选参考：`docs/style-guide.md`、`docs/character-anchors.md`。

## 二、故事 JSON 结构

```json
{
  "no": 2,
  "folder": "第二章-血与火的抉择",
  "title": "血与火的抉择",
  "summary": "一句话中文主线（用于分镜脚本）",
  "pages": [
    {
      "page": "P01",
      "title_cn": "四到八字小标题",
      "layout_id": "SB-004",
      "layout_name": "顶部大格开场",
      "layout_en": "A 3-panel Chinese historical manhua comic page, 1 wide panel on top and 2 panels below (top-bottom layout), clean black ink panel borders with narrow white gutters.",
      "setting_en": "English SETTING sentence: place, time of day, weather/light, atmosphere.",
      "setting_cn": "中文场次（可选）",
      "panels": [
        {"pos": "top, wide establishing shot", "desc": "English visual description ... Leave a clean pale area at ... for a caption."}
      ],
      "leave": "the upper-left corner of panel 1, ...",
      "bubbles": [
        {"speaker": "旁白", "style": "caption", "text": "第一行\n第二行", "size": 21, "max_w": 260, "slot": "top-left", "align": "left"},
        {"speaker": "王不悔", "style": "round", "text": "第一行\n第二行", "size": 26, "max_w": 170, "slot": "lower-left", "face": [0.21, 0.58, 0.08, 0.08], "tail_to": [0.25, 0.62]}
      ]
    }
  ]
}
```

- `pages` 必须正好 3 页，`page` 依次 `"P01"`、`"P02"`、`"P03"`。
- 每页 3 或 4 格（`panels` 3–4 项），每格 `pos` + `desc`。
- `summary` 必填，25–60 字，说明本章主线。

## 三、页面版式模板（写 desc 时按模板想象构图；slot/face 坐标也照模板估）

| 模板 | 面板几何（页面分数，W=宽 H=高） |
|---|---|
| **T1 顶部大格 + 下方两格** `layout_id` 可用 SB-004/SB-005/SB-027 | P1 全宽 y 0–0.48；P2 左下 x 0–0.49, y 0.50–0.98；P3 右下 x 0.51–1, y 0.50–0.98 |
| **T2 上方两格 + 底部大格** SB-027/SB-006/SB-007 | P1 左上 x 0–0.49, y 0–0.48；P2 右上 x 0.51–1, y 0–0.48；P3 全宽 y 0.50–0.98 |
| **T3 三格竖叠（由远到近/上中下）** SB-023/SB-019/SB-050 | P1 全宽 y 0–0.30；P2 全宽 y 0.32–0.62；P3 全宽 y 0.64–0.98 |
| **T4 左大竖格 + 右两格叠** SB-033/SB-003/SB-025 | P1 左 x 0–0.55, y 0–0.98；P2 右上 x 0.57–1, y 0–0.48；P3 右下 x 0.57–1, y 0.50–0.98 |
| **T6 四格 2×2** SB-001/SB-008/SB-025 | P1 左上、P2 右上、P3 左下、P4 右下（x 0–0.49 / 0.51–1，y 0–0.48 / 0.50–0.98） |

**规矩**：
- 同一章 P01→P02→P03 **不得连续两页用同一模板**；P01 建议 T1 或 T4 开场，P03 收在动作/情绪高点或钩子。
- `layout_en` 第一句必须写清几格和排布（参考样板与第 1 章措辞）。例如：
  - T1：`A 3-panel Chinese historical manhua comic page, 1 wide panel on top and 2 panels below (top-bottom layout), clean black ink panel borders with narrow white gutters.`
  - T2：`A 3-panel Chinese historical manhua comic page, 2 panels on top and 1 wide panel below (top-bottom layout), clean black ink panel borders with narrow white gutters.`
  - T3：`A 3-panel Chinese historical manhua comic page with three panels stacked vertically from top to bottom, progressing from a wide shot to a closer shot to a dramatic close-up, clean black ink panel borders with narrow white gutters.`
  - T4：`A 3-panel Chinese historical manhua comic page with one tall panel on the left and two panels stacked on the right, dramatic diagonal gutters, clean black ink panel borders with narrow white gutters.`
  - T6：`A 4-panel Chinese historical manhua comic page in a 2×2 grid, clean black ink panel borders with narrow white gutters.`
- 每格 `desc` 长度 **350–1100 字符**（英文），写清：景别、构图位置（左/中/右/前景/背景）、人物（**整句逐字复制锚定句**）、动作三时态（瞬间 + 前一瞬/后一瞬的势）、表情、服装/武器状态、光源方向、背景环境、气氛，最后写 `Leave ...` 留白区（必须与气泡 slot 对应）。
- `setting_en` 25–60 个英文词：地点、天光（白天冷灰蓝/夜战火把橙光/海雾等）、烟尘。
- 英文里**不得出现任何中文字符**；不得写旗号/铭文/题字；不许出现气泡、文字、拟声词。
- 人物/场景锚定句从 `docs/characters-anchors-en.md` 逐字复制，可改写前后衔接语但锚定句本身不许缩写或改动。
- 每格都要守住「质检卡共性问题五条」：护手写死、刀鞘补入、薄冰写具体、火炮只在船上/阵地上、战袍损伤前置（见 `docs/characters-anchors-en.md` 末节）。

## 四、气泡（文字全部中文，由脚本叠加）

每页 **3 个气泡为佳，最多 4 个**；至少 1 个 `caption` 旁白。气泡顺序按读序（上→下，左→右）排列。

### 样式与字号
- `caption`：旁白框（最多 48 字；建议 2–3 行；行宽 ≤ 11 字；`max_w` 用 240–300；`size` 21；`align: left`；**必须给合法 slot**）。
- `round`：对白气泡（最多 26 字；2–3 行；每行 ≤ 5–6 字；`max_w` 170；`size` 26）。
- `shout`：喊话（短，1–2 行；`size` 30；`max_w` 160–180）。
- 文字里用显式 `\n` 分行（JSON 里写 `\n`）；**不要**写空格缩进。
- 台词尽量取自原文或贴合原文语气，可压缩，不要编造与原文矛盾的剧情。

### slot（气泡左上角锚点，页面固定槽位）
可选值：`top-left` `top-right` `upper-left` `upper-right` `mid-left` `mid-right` `lower-left` `lower-right` `bottom-left` `bottom-right`。
- left 列 x=24，right 列右边距 24；行 y：top=18、upper=300、mid=600、lower=900、bottom=底部（距底 22）。
- 旁白常用 `top-left` / `top-right` / `upper-left` / `upper-right` / `lower-left` / `lower-right`。
- 对白常用 `lower-left` / `lower-right` / `bottom-left` / `bottom-right` / `mid-left` / `mid-right` / `upper-left` / `upper-right`。
- 气泡必须落在对应说话人所在格的范围内，并与该格 `desc` 里的 `Leave ...` 留白区对应。

### face / tail_to（对白气泡必填 face）
- `face`: `[fx, fy, fw, fh]`，均为 0–1 页面分数，框住说话人脸（约 `0.08–0.10` 宽、`0.08–0.10` 高）。
- `tail_to`: `[tx, ty]`，嘴部/面部中心，通常等于 face 中心；可省略（脚本自动取 face 中心）。
- **face 必须按你写的构图估准**：模板几何 + 你在 desc 里写的人物位置（例：T1 的 P2 左半格人物脸部约在 x 0.20–0.35、y 0.58–0.70）。气泡与 face 不得重叠（校验会查）。尽量让气泡槽位离 face 较近（尾巴短才好看）。
- 旁白 `caption` 不要写 `face` / `tail_to`。

### 每页气泡数建议
- 3 个：1 旁白 + 1–2 对白；或 2 旁白 + 1 对白。
- 4 个：2 旁白 + 2 对白（注意 slot 错开行高，避免同列/邻行警告）。

## 五、校验（必须做）

写完每章后运行：
```bash
python3 pipeline/validate_story.py volume1/story/chNN.json
```
- 必须 **exit 0**（无 ERROR）。
- 输出里的 `warn` 尽量清零：特别是几何警告（气泡越界 / 压脸 / 尾巴穿物 / 互相重叠 / 相邻跳读）必须通过调整 `slot` / `face` / 缩短文字修掉；纯行宽提醒（自动折行）也尽量修。
- 命令会打印 lettering 的「已合成…」日志，是正常模拟输出，不用管。

## 六、交付

对分配到的每一章，写出 `volume1/story/chNN.json`（NN 两位，如 ch03.json），全部通过校验后，回复：
- 写出的文件列表（每章一行：文件名、标题、prompt 字数、校验 exit code、剩余 warnings 数）
- 任何你没把握的剧情点/人物外观（简短说明）
不要修改 story/ 之外任何文件，不要动 `ch01`、`ch02`。
