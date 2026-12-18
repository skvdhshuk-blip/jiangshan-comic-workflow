# 画风指南（全书锁定）

> 本文件是《江山坤舆复》漫画版唯一的画风事实源。所有分镜提示词、所有页都从这里取锚定词，不许临时改画风。
> 依据 `skills/yemo-comic-generator/references/一致性硬档.md`：**先把不能松的东西写死，再逐页加场景。**

## 一、本书画风定位

- **风格编号参考**：夜秣画风库 **#188 中式复古连环画**（黑色细线、旧纸、有限色、传统叙事）+ **#136/#138 水墨人物**的气质（手绘墨线、衣袂流动、留白与纸纹）
- **画风名**：**新国风墨线战争连环画**（写实比例 6~7 头身，非 Q 版）
- **时代**：明末（大宁永和年间）辽东，冬季
- **Q 版开关**：**乙 · 纯漫画版**（全书不出现二头身 Q 版；情绪靠镜头/眼神/手部特写 + 留白）

## 二、画风锚定词（英文，写进每一页提示词）

```
Chinese historical manhua comic, new-Guofeng ink-line style: fine black ink linework with brush-like varied lineweight,
muted cel shading with painterly texture, realistic 6.5-head proportions, cinematic composition.
Color palette: cold desaturated blue-grey and slate winter tones, with warm amber firelight and torchlight accents;
restrained red accents only for banners, seals and blood. Textured paper-grain feel. High detail, no chibi.
```

### 光影与密度

| 项 | 规则 |
|---|---|
| 全局色调 | 冷蓝灰 / 铅灰冬景为底，火光橙与战旗红为强调色 |
| 光源 | 室外：惨白低角度冬日天光；夜战：火把/火炮火光从下往上 |
| 线条 | 外轮廓略粗、内部线细；头发成组块面，衣褶只出现在受力处 |
| 背景 | 远景信息完整（船队、营地、海面浮冰），特写简化留白 |

## 三、禁字令（图字分离 · 文字模式 C 全后加）

所有正文页生图提示词**必须**带上；中文旁白/对白/拟声词一律由 `lettering.py` 后期叠加（零错字）：

```
TEXT RULE: Absolutely no text in the artwork: no letters, no writing, no Chinese characters, no speech balloons,
no captions, no sound effects, no watermark, no signature, no page border. Leave clean low-detail empty areas
where speech balloons will be placed later. Keep faces and key actions unobstructed.
```

## 四、页规格

| 项 | 规则 |
|---|---|
| 页尺寸 | 竖页 **1088×1536**（≈A4 竖版，32 的倍数），横格/满版另写 |
| 分格线 | 黑色细格线 + 窄白槽（clean black ink panel borders with narrow white gutters） |
| 每页格数 | 2~5 格（本卷以 3~4 格为主） |
| 页眉页脚 | **不画进图里**，全部由组版/扉页脚本加 |
| 文字层 | `页-XX/气泡表.json` → `lettering.py` → `成品页.png`（改台词不重画） |

## 五、单格生成规格（分格拼版备选路线）

当某一格必须精细控制时，走「逐格生成 + PIL 拼版」：宽格 1344×576（2.33:1）、竖格 672×800（0.84:1），
早期逐格拼版脚本见 `pipeline/legacy/`（仅作参考）。正文主线仍是整页直出 + 图字分离。

## 六、禁用项（Negative）

- 不要日漫大眼萌系/NTR风格、不要 Q 版、不要 3D 卡通渲染
- 不要现代物品（拉链、钢盔、徽章、眼镜、电线）
- 不要模型自己画任何汉字/印章/旗号文字（旗帜只画纹样或空白色块）
- 不要多余水印、签名、对话框（留白由提示词描述）
