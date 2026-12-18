"""早期原型：把第一章切成 6 个分格逐格生成（后被「整页直出 + 图字分离」主线取代，仅作参考）。

配置读取顺序：环境变量 STRATA_CFG > ~/.config/strata-image.json
输出目录：环境变量 STRATA_OUT_DIR（默认 build/comic）
"""
import json, time, urllib.request, base64, pathlib, os

cfg_path = pathlib.Path(os.environ.get("STRATA_CFG", str(pathlib.Path.home() / ".config" / "strata-image.json")))
cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
key = cfg.get("api_key", "")
base = cfg.get("base_url") or f"http://127.0.0.1:{cfg.get('port') or 8080}"
outdir = pathlib.Path(os.environ.get("STRATA_OUT_DIR", "build/comic"))
outdir.mkdir(parents=True, exist_ok=True)

STYLE = ("Chinese historical manhua comic art, detailed ink line art, dramatic cel shading, cinematic lighting, "
         "cold blue-grey winter palette with warm orange firelight accents, painterly textured background, high detail, "
         "no text, no speech bubbles, no watermark, no frame border")
SETTING = "early winter in late Ming-era northeastern China, frost and thin ice on the sea, cold wind, overcast sky"

WANG = ("Wang Buhui, a handsome young Chinese warrior in his twenties with a sharp jawline, handsome refined features, high nose bridge, "
        "black hair tied in a topknot, wearing a worn rough cloth battle robe, wielding a long single-edged Chinese sabre")
AHAMA = ("a huge enemy Jin general in heavy dark lamellar armor and a conical iron helmet, holding an exceptionally long spiked iron mace "
         "with both hands, standing at the front of his elite troops")

PANELS = [
    ("p1", 1344, 576, 101,
     f"Wide cinematic establishing banner panel. {SETTING}. Near the small island of Pi Island between Liaodong and Korea, thin ice crystals float on the sea glittering in pale winter sunlight. "
     f"A vast enemy fleet of tall-masted wooden warships with war banners gathers on the horizon, towering masts like a forest, Jin generals in dark armor standing on the decks "
     f"looking down at the tiny island. In the foreground the low rocky island with scattered military tents and a lone high ridge. Ominous epic mood. {STYLE}"),
    ("p2", 672, 800, 102,
     f"Vertical comic panel. {SETTING}. On a high ridge of the island, {WANG} stands tall looking out over the cold sea, brow slightly furrowed, wind blowing his robe, "
     f"a weathered rough cloth war robe, the huge enemy fleet on the horizon; behind him scattered army tents on the island and worried Chinese soldiers with spears watching the sea, "
     f"a young soldier running up the slope to report. Hidden-ridge composition, sense of looming danger. {STYLE}"),
    ("p3", 672, 800, 103,
     f"Vertical explosive action panel. {SETTING}. Enemy red-coated cannon batteries fire from ships at sea, bright muzzle flashes and thick smoke, cannonballs slam into the island camp, "
     f"wooden huts blown apart into flying splinters, flames and sparks erupting, Chinese soldiers thrown back, running and shouting amid smoke and debris, "
     f"red fire light against cold grey-blue sky, violent dynamic diagonal composition. {STYLE}"),
    ("p4", 672, 800, 104,
     f"Vertical dramatic close-up panel. {SETTING}, smoke and embers in the background. {WANG} draws his long single-edged Chinese sabre, the engraved blade gleaming cold in the firelight, "
     f"his eyes firm and resolute, jaw set, facing the direction of the advancing enemy, wind whipping his hair and worn war robe, dramatic rim light. {STYLE}"),
    ("p5", 672, 800, 105,
     f"Vertical fierce battle panel. On the icy beach of the island, {SETTING}, blood-reddened surf, {WANG} leads ragged Chinese soldiers resisting behind rocks and wooden barricades, "
     f"blades clashing, while a column of elite Jin heavy infantry in gleaming armor advances in strict formation through smoke; at their front {AHAMA}, "
     f"dark war banners, sparks, arrow volleys, chaotic melee in the foreground, cold blue and fire orange contrast. {STYLE}"),
    ("p6", 1344, 576, 106,
     f"Wide cinematic closing banner. {SETTING}, the battlefield filled with smoke, fire and distant cannon flashes. In the center foreground {WANG} stands upright like an immovable mountain, "
     f"his worn war robe soaked and torn, gripping his long single-edged sabre across his body, eyes sharp as a hawk fixed on the advancing enemy, wind and ash swirling around him, "
     f"behind him a thin line of Chinese soldiers holding the position, epic heroic resolve. {STYLE}"),
]

def gen(name, w, h, seed, prompt):
    body = {"prompt": prompt, "size": f"{w}x{h}", "seed": seed, "response_format": "b64_json"}
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {key}"}
    req = urllib.request.Request(base + "/v1/images/generations", data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=1800) as r:
        data = json.loads(r.read())
    img = base64.b64decode(data["data"][0]["b64_json"])
    out = outdir / f"{name}.png"
    out.write_bytes(img)
    fig = data.get("strata", {})
    print(f"{name}: ok {round(time.time()-t0,1)}s {len(img)}B policy={fig.get('gpu_policy')}", flush=True)

for name, w, h, seed, prompt in PANELS:
    try:
        gen(name, w, h, seed, prompt)
    except Exception as e:
        print(f"{name}: FAILED {type(e).__name__}: {e}", flush=True)
print("ALL DONE", flush=True)
