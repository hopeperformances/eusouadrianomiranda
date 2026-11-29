#!/usr/bin/env python3
"""Roda na SUA máquina (precisa de internet livre, ffmpeg e `pip install faster-whisper`).
Uso: python3 transcrever.py [linha_inicial] [linha_final]
Gera transcricoes/aula-NNN.json (NNN = linha da planilha) com segmentos e palavras com tempo,
e frames/aula-NNN/ com 1 quadro a cada 10s para a revisão visual."""
import json, subprocess, sys, pathlib
from faster_whisper import WhisperModel

man = json.load(open(pathlib.Path(__file__).with_name("manifesto.json"), encoding="utf-8"))
lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
hi = int(sys.argv[2]) if len(sys.argv) > 2 else 10**6
out = pathlib.Path("transcricoes"); out.mkdir(exist_ok=True)
model = WhisperModel("large-v3", compute_type="auto")
cache = {}
for it in man:
    if it["tipo"] != "video" or not lo <= it["linha"] <= hi:
        continue
    dest = out / f"aula-{it['linha']:03d}.json"
    if dest.exists():
        continue
    url = it["url"]
    if url in cache:  # duplicatas (71=72, 97=98): reaproveita
        dest.write_text(cache[url].read_text(encoding="utf-8"), encoding="utf-8"); continue
    wav = f"/tmp/aula-{it['linha']:03d}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", url, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    segs, info = model.transcribe(wav, language="pt", word_timestamps=True, vad_filter=True)
    data = {"linha": it["linha"], "modulo": it["modulo"], "url": url, "duracao_s": info.duration,
            "segmentos": [{"inicio": s.start, "fim": s.end, "texto": s.text,
                           "palavras": [{"p": w.word, "inicio": w.start, "fim": w.end, "prob": w.probability} for w in s.words]}
                          for s in segs]}
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    cache[url] = dest
    fr = pathlib.Path("frames") / f"aula-{it['linha']:03d}"; fr.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", url, "-vf", "fps=1/10,scale=1280:-1",
                    str(fr / "t%05d.jpg")], check=True)  # t00001 = 0s, t00002 = 10s...
    print("ok", dest)
