#!/usr/bin/env python3
"""Roda na SUA máquina (precisa de internet livre, ffmpeg e `pip install faster-whisper`).
Uso: python3 transcrever.py [linha_inicial] [linha_final]
Gera transcricoes/aula-NNN.json (NNN = linha da planilha) com segmentos e palavras com tempo,
e frames/aula-NNN/ com 1 quadro a cada 10s para a revisão visual."""
import numpy as np, json, os, subprocess, sys, pathlib, time
from faster_whisper import WhisperModel

man = json.load(open(pathlib.Path(__file__).with_name("manifesto.json"), encoding="utf-8"))
lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
hi = int(sys.argv[2]) if len(sys.argv) > 2 else 10**6
out = pathlib.Path("transcricoes"); out.mkdir(exist_ok=True)
if os.environ.get("HTTPS_PROXY") and not os.environ.get("http_proxy"):
    os.environ["http_proxy"] = os.environ["HTTPS_PROXY"]  # ffmpeg só lê http_proxy
model = WhisperModel(os.environ.get("WHISPER_MODEL", "large-v3"), compute_type=os.environ.get("WHISPER_COMPUTE", "auto"))
cache = {}
fila = [int(n) for n in os.environ["LINHAS"].split(",")] if os.environ.get("LINHAS") else None
by = {i["linha"]: i for i in man}
for it in ([by[n] for n in fila] if fila else man):
    if it["tipo"] != "video" or not lo <= it["linha"] <= hi or it.get("escopo"):
        continue
    dest = out / f"aula-{it['linha']:03d}.json"
    if dest.exists():
        continue
    url = it["url"]
    if url in cache:  # duplicatas (71=72, 97=98): reaproveita
        dest.write_text(cache[url].read_text(encoding="utf-8"), encoding="utf-8"); continue
    wav = f"/tmp/aula-{it['linha']:03d}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", url, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    audio = np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",wav,"-f","f32le","-ac","1","-ar","16000","-"],check=True,capture_output=True).stdout, dtype=np.float32)  # evita bug do PyAV
    segs, info = model.transcribe(audio, language="pt", word_timestamps=True, vad_filter=True)
    data = {"linha": it["linha"], "modulo": it["modulo"], "url": url, "duracao_s": info.duration,
            "segmentos": [{"inicio": s.start, "fim": s.end, "texto": s.text,
                           "palavras": [{"p": w.word, "inicio": w.start, "fim": w.end, "prob": w.probability} for w in s.words]}
                          for s in segs]}
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    cache[url] = dest
    fr = pathlib.Path("frames") / f"aula-{it['linha']:03d}"; fr.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", url, "-vf", "fps=1/10,scale=1280:-1",
                    str(fr / "t%05d.jpg")], check=True)  # t00001 = 0s, t00002 = 10s...
    print("ok", dest, f"{info.duration:.0f}s de áudio", flush=True)
