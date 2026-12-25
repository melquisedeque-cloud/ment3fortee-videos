#!/usr/bin/env python3
"""Mede um vídeo curto: cortes, ritmo, paleta, volume e folhas de quadros.
Uso: python3 desmontar.py VIDEO PASTA_DE_SAIDA"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def run(args):
    r = subprocess.run(args, capture_output=True)
    if r.returncode:
        sys.exit("Erro ao ler o vídeo: " + r.stderr.decode(errors="replace")[-400:])
    return r.stdout

def main(video, out):
    os.makedirs(out, exist_ok=True)
    video = os.path.abspath(video)
    info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video]))
    if not any(s["codec_type"] == "video" for s in info["streams"]):
        sys.exit("O arquivo não tem imagem de vídeo.")
    dur = float(info["format"]["duration"])
    # quadros pequenos, 10 por segundo, para cortes e paleta
    fps, w, h = 10, 90, 160
    raw = run(["ffmpeg", "-v", "error", "-i", video, "-vf",
               f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.int16)
    d = np.abs(np.diff(fr, axis=0)).mean((1, 2, 3)) if len(fr) > 1 else np.zeros(0)
    cuts = []
    for i, v in enumerate(d):
        near = np.delete(d[max(0, i - 8):i + 9], min(i, 8))
        if v > 12 and v > 3 * (np.median(near) if len(near) else 0) + 4:
            t = round((i + 1) / fps, 1)
            if not cuts or t - cuts[-1] >= 0.4:
                cuts.append(t)
    pts = [0] + cuts + [dur]
    im = Image.fromarray(fr[::5].reshape(-1, w, 3).astype(np.uint8)).quantize(6)
    pal = im.getpalette()
    tot = im.size[0] * im.size[1]
    paleta = [{"cor": "#%02x%02x%02x" % tuple(pal[3 * i:3 * i + 3]), "porcento": round(100 * n / tot)}
              for n, i in sorted(im.getcolors(), reverse=True)]
    # cor de destaque: a cor viva mais comum, mesmo ocupando pouca area
    px = fr[::5].reshape(-1, 3); mx, mn = px.max(1), px.min(1)
    viva = px[(mx > 150) & (mx - mn > 0.6 * mx)]
    destaque = None
    if len(viva) > 0.002 * len(px):
        q, n = np.unique(viva // 32, axis=0, return_counts=True)
        destaque = "#%02x%02x%02x" % tuple(int(x) for x in viva[(viva // 32 == q[n.argmax()]).all(1)].mean(0))
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    m = {"duracao_s": round(dur, 1), "tamanho_do_arquivo_de_video": f'{vs["width"]}x{vs["height"]}',
         "cortes_provaveis_s": cuts, "cortes_por_10s": round(len(cuts) / dur * 10, 1),
         "plano_medio_s": round(dur / (len(cuts) + 1), 1),
         "plano_mais_longo_s": round(max(b - a for a, b in zip(pts, pts[1:])), 1),
         "movimento_por_segundo": [round(float(d[i:i + fps].mean()), 1) for i in range(0, len(d), fps)],
         "paleta": paleta, "cor_de_destaque": destaque, "tem_audio": any(s["codec_type"] == "audio" for s in info["streams"])}
    if m["tem_audio"]:
        a = np.frombuffer(run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "8000",
                               "-f", "s16le", "-"]), np.int16) / 32768
        m["volume_db_por_segundo"] = [round(float(20 * np.log10(np.sqrt((a[i:i + 8000] ** 2).mean()) + 1e-5)), 1)
                                      for i in range(0, len(a), 8000)]
    json.dump(m, open(os.path.join(out, "medidas.json"), "w"), ensure_ascii=False, indent=1)

    font = ImageFont.load_default(26)
    def quadro(t):
        b = run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1",
                 "-vf", "scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:-1:-1",
                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        if len(b) < 360 * 640 * 3:
            return Image.new("RGB", (360, 640))
        q = Image.frombytes("RGB", (360, 640), b[:360 * 640 * 3])
        dr = ImageDraw.Draw(q); dr.rectangle((0, 604, 104, 640), fill="black")
        dr.text((8, 606), f"{t:.1f} s", fill="white", font=font)
        return q
    def folha(ts, nome, col):
        im = Image.new("RGB", (col * 360, -(-len(ts) // col) * 640))
        for i, t in enumerate(ts):
            im.paste(quadro(t), (i % col * 360, i // col * 640))
        im.save(os.path.join(out, nome), quality=88)
    fim = max(0, dur - 0.15)
    folha([min(fim, x) for x in (0, .5, 1, 1.5, 2, 3)], "inicio.jpg", 6)
    n = min(36, max(6, round(dur / 1.5)))
    ts = list(np.linspace(0, fim, n))
    for k in range(0, n, 12):
        folha(ts[k:k + 12], f"folha_{k // 12 + 1}.jpg", 6)
    print(json.dumps(m, ensure_ascii=False))

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
