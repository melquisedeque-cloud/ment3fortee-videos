#!/usr/bin/env python3
"""Narração com a voz Faber (pt-BR, Piper, gravações em CC0), escolhida pelo dono em 25/12/2026.

  python3 narrar.py falas FALAS.json PASTA_TEMPORARIA
     FALAS.json: [{"texto": "Você parou, e continua cansado?", "tipo": "pergunta", "pausa": 0.5}, ...]
     tipo: "afirmacao", "pergunta" (sim ou não) ou "pergunta_aberta" (qual, quem, o que...)
     opcional "inicio": segundo mínimo em que a fala começa
     Gera voz.wav e tempos.json (início e fim de cada fala, para sincronizar o texto na tela).

  python3 narrar.py misturar VIDEO TRILHA.wav PASTA_TEMPORARIA/voz.wav SAIDA.mp4
     Abaixa a trilha enquanto a voz fala e nivela o volume.

Dependências: pip install piper-tts sherpa-onnx pyworld soundfile scipy --break-system-packages
Os modelos são baixados para PASTA_TEMPORARIA. Nunca salvar modelos no repositório."""
import difflib, io, json, os, re, subprocess, sys, wave
import numpy as np

REL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
VOZ, OUVIDO = "vits-piper-pt_BR-faber-medium", "sherpa-onnx-whisper-small"
ALVO = {"pergunta": 5.0, "pergunta_aberta": 2.5, "afirmacao": -3.0}  # subida ou queda no fim, em semitons
TOMADAS = 14

def baixar(tipo, nome, pasta):
    if not os.path.isdir(os.path.join(pasta, nome)):
        arq = os.path.join(pasta, nome + ".tar.bz2")
        subprocess.run(["curl", "-fsSL", "--retry", "2", "-o", arq, f"{REL}{tipo}/{nome}.tar.bz2"], check=True)
        subprocess.run(["tar", "xjf", arq, "-C", pasta], check=True); os.remove(arq)
    return os.path.join(pasta, nome)

def entonacao(x, sr):
    import pyworld as pw
    from scipy.signal import medfilt
    x = x.astype(np.float64)
    f, _ = pw.harvest(x, sr, f0_floor=60, f0_ceil=520); m = np.median(f[f > 0])
    f, _ = pw.harvest(x, sr, f0_floor=max(60, m * .62), f0_ceil=m * 1.9)
    z = medfilt(f[f > 0], 7); z = 12 * np.log2(z / np.median(z)); n = len(z)
    return np.percentile(z, 90) - np.percentile(z, 10), np.percentile(z[int(.86 * n):], 80) - np.median(z[int(.4 * n):int(.8 * n)])

def limpo(t):
    return re.sub(r"\bpara\b", "pra", re.sub(r"[^\w ]", "", t.lower())).strip()

def falas(arq, pasta):
    import sherpa_onnx, soundfile as sf
    try: from piper_tts import PiperVoice, SynthesisConfig
    except ImportError: from piper import PiperVoice, SynthesisConfig
    os.makedirs(pasta, exist_ok=True)
    lista = json.load(open(arq, encoding="utf-8"))
    for l in lista:
        if l["tipo"] not in ALVO: sys.exit("tipo inválido: " + l["tipo"])
    voz = PiperVoice.load(os.path.join(baixar("tts-models", VOZ, pasta), "pt_BR-faber-medium.onnx"))
    w = os.path.join(baixar("asr-models", OUVIDO, pasta), "small-")
    asr = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=w + "encoder.int8.onnx", decoder=w + "decoder.int8.onnx",
                                                     tokens=w + "tokens.txt", language="pt", num_threads=2)
    trechos, tempos, t, sr, ruins = [], [], 0.0, 22050, 0
    for l in lista:
        cand, alvo = [], ALVO[l["tipo"]]
        for k in range(TOMADAS):
            b = io.BytesIO(); wv = wave.open(b, "wb")
            voz.synthesize_wav(l["texto"], wv, SynthesisConfig(length_scale=1.04 + .04 * (k % 4), noise_scale=.75 + .08 * (k % 3), noise_w_scale=.9))
            wv.close(); b.seek(0); a, sr = sf.read(b, dtype="float32")
            try: var, fim = entonacao(a, sr)
            except (ValueError, IndexError): continue
            erro = max(0, alvo - fim) if alvo > 0 else max(0, fim - alvo)
            cand.append((erro + .5 * abs(var - 9.4) + .2 * abs(fim - alvo), var, fim, a))
        if not cand: sys.exit("Nenhuma tomada utilizável: " + l["texto"])
        cand.sort(key=lambda c: c[0]); melhor = None
        for c in cand[:8]:
            s = asr.create_stream(); s.accept_waveform(sr, c[3]); asr.decode_stream(s); ouvido = s.result.text.strip()
            q = difflib.SequenceMatcher(None, limpo(l["texto"]), limpo(ouvido)).ratio()
            if melhor is None or q > melhor[0]: melhor = (q, c, ouvido)
            if q > .93: break
        q, c, ouvido = melhor; a = c[3]
        ix = np.where(np.abs(a) > .01)[0]; a = a[max(0, ix[0] - 200):ix[-1] + 1500].copy()
        a *= .09 / np.sqrt((a ** 2).mean()); a[:180] *= np.linspace(0, 1, 180); a[-1200:] *= np.linspace(1, 0, 1200)
        t0 = max(t, float(l.get("inicio", 0))); trechos.append((t0, a)); t = t0 + len(a) / sr
        tempos.append({"texto": l["texto"], "inicio": round(t0, 2), "fim": round(t, 2)}); t += float(l.get("pausa", .4))
        ruim = q < .85; ruins += ruim
        print(f"{'REVISAR' if ruim else 'ok     '} {t0:5.2f}s variação {c[1]:4.1f} fim {c[2]:+5.1f} | ouvido: {ouvido}")
    o = np.zeros(int(t * sr) + sr, np.float32)
    for t0, a in trechos: i = int(t0 * sr); o[i:i + len(a)] += a
    sf.write(os.path.join(pasta, "voz.wav"), np.clip(o, -.98, .98), sr)
    json.dump(tempos, open(os.path.join(pasta, "tempos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Total:", tempos[-1]["fim"], "s")
    if ruins: sys.exit(f"{ruins} fala(s) mal compreendida(s): reescreva a frase com outras palavras e rode de novo.")

def misturar(video, trilha, voz, saida):
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True, check=True).stdout.strip()
    f = ("[2:a]highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:makeup=2,aresample=44100,pan=stereo|c0=c0|c1=c0,apad,asplit[v][s];"
         "[1:a]aresample=44100,volume=0.45,apad[m];[m][s]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=450[d];"
         "[d][v]amix=2:normalize=0,loudnorm=I=-15:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", trilha, "-i", voz, "-filter_complex", f, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-b:a", "192k", "-t", d, "-movflags", "+faststart", saida], check=True)

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "falas": falas(*a[1:])
    elif len(a) == 5 and a[0] == "misturar": misturar(*a[1:])
    else: sys.exit(__doc__)
