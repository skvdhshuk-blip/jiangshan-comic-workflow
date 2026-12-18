# 角色锚定（一致性硬档）

> 依据 `skills/yemo-comic-generator/references/一致性硬档.md`：**脸三特征（眼部 / 眉形 / 下段）不依赖发型**；
> 每个角色分三层：**角色恒常**（全书不变）→ **场次状态**（本场穿的/拿的）→ **单格覆盖**（仅本格例外）。
> 我们目前的链路是文生图（无参考图输入），所以每页提示词里**完整复制这三特征的英文锚定句**。

---

## 王不悔（主角）

| 层 | 内容 |
|---|---|
| **身份** | 大宁军将领（第一卷为宁军将领，后自立为辽王、大宁皇帝），约二十八岁 |
| **眼部** | 内双偏窄，眼尾微上挑，瞳色近黑，目光锐利如猎鹰，高光克制只留一点 |
| **眉形** | 剑眉：粗而直，眉尾收尖，眉骨清晰，距眼略近 |
| **下段** | 下颌线棱角分明偏方、转角利落；下巴略方；鼻梁高挺 |
| **恒常** | 黑发束顶髻，几缕碎发垂鬓；身材挺拔 |
| **场次：第一卷·皮岛起家** | 深灰褐色粗布战袍（交领右衽、束布腰带、磨损破旧），布靴 |
| **武器** | 长柄单刃佩刀（刀身素净，**不交给模型画“忠义”二字**，字由旁白交代）；番外可用贴身短匕“饮血匕” |
| **表情集** | （待出：正/四分之三/正侧/仰/俯 + 平/惊/怒/哀/笑/无语） |

**英文锚定句（每页复制）**
```
Wang Buhui, a handsome Chinese warrior in his late twenties with a sharp square jawline, sword-shaped eyebrows,
narrow sharp eyes with slightly upturned outer corners, high nose bridge, black hair in a topknot with loose strands,
wearing a worn dark grey-brown rough cloth war robe tied with a cloth sash, wielding a plain single-edged long sabre
```

---

## 金蓉（女主）

| 层 | 内容 |
|---|---|
| **身份** | 王不悔之妻、大宁永正朝皇后，得力副将与谋主，约二十六岁 |
| **眼部** | 杏眼，眼尾平而清亮，瞳色深褐，眼神沉静机敏 |
| **眉形** | 细长平直，眉峰微扬 |
| **下段** | 鹅蛋脸，下颌线柔和但下巴利落，鼻梁秀挺 |
| **恒常** | 黑发高马尾/利落束发，英气清丽 |
| **场次：第一卷（后期出场）** | 深青色轻甲或劲装 + 深色披风，革带束腰 |
| **武器** | 细长直刃双手刀（轻便剑器） |
| **表情集** | （待出） |

**英文锚定句**
```
Jin Rong, a beautiful smart Chinese woman in her twenties, oval face, bright almond eyes, straight slender eyebrows
with a slightly raised peak, black hair in a high ponytail, wearing dark teal light armor and a dark cloak,
wielding a slim straight sword
```

---

## 阿哈玛（第一章敌方主将）

| 层 | 内容 |
|---|---|
| **身份** | 金军主将，约三十七八岁，身高体壮 |
| **眼部** | 眼窝深、眼裂细长、目光凶狠 |
| **眉形** | 浓眉、眉尾上挑 |
| **下段** | 宽方下颌、络腮短髯，鼻梁宽 |
| **恒常** | 肩宽背厚、金刚怒目 |
| **场次：第一章** | 黑铁重甲（肩带兽面吞肩、护项），锥形铁盔带缨 |
| **武器** | 超长狼牙棒（约寻常兵器两倍长，铁棒顶端嵌满尖刺）；第二章起骑通体漆黑的高大战马 |
| **表情集** | 待出 |

**英文锚定句**
```
Ahama, a huge rugged Jin general in his late thirties, thick eyebrows rising at the outer ends, deep-set narrow eyes,
broad square jaw with short stubble, wearing heavy black iron lamellar armor with beast-head shoulder guards
and a conical iron helmet, wielding an exceptionally long spiked iron mace twice the length of ordinary weapons
```

---

## 群像

| 角色 | 外观 | 英文锚定句 |
|---|---|---|
| 宁军士兵 | 破旧灰褐布衣/旧棉甲、皮帽或头巾、长矛腰刀，面有菜色但眼神倔强 | `ragged Chinese soldiers of the Ning army in worn grey-brown padded jackets and cloth caps, carrying spears and sabres` |
| 金军精锐 | 黑铁重甲、甲片冷亮、队列严整、深红战旗（旗面只画纯色或纹样） | `elite Jin heavy infantry in gleaming black iron armor, marching in strict formation under plain dark red banners` |
| 金军水手/炮手 | 暗色短褂、皮甲背心 | `Jin sailors and gunners in dark short jackets and leather vests` |

---

## 跨格规则

1. **每页复制**：凡出场的角色，英文锚定句整句写进该页提示词（含脸部三特征），不许缩写。
2. **同场固定**：同一页/相邻页的服装、发式、武器、光源方向不变；跨场换装写入分镜脚本的「场次状态」。
3. **单格覆盖**：某格特例（如战袍染血、披风撕裂）必须在分镜脚本该格写明，并只改该格的描述。
4. **文字不交给模型**：任何汉字（忠义、旗号、印章）一律不写进生图提示词，由组版脚本/旁白处理。
