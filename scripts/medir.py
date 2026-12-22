"""Medidas exactas de un vídeo, sin IA: cortes de plano, texto en pantalla (OCR),
ritmo de habla y volumen. La IA las usa como datos ciertos en vez de adivinarlos."""
import glob, os, re, shutil, subprocess, unicodedata

OCR_PASO = 0.5
_ocr = None


def _ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr


def cortes(src, umbral=0.30):
    """Segundos exactos donde cambia el plano."""
    err = _ff(["-i", src, "-vf", f"scale=320:-2,select='gt(scene,{umbral})',showinfo", "-an", "-f", "null", "-"])
    ts = [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", err)]
    out = []
    for t in ts:
        if t > 0.15 and (not out or t - out[-1] > 0.25):
            out.append(t)
    return out


def _norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9ñ ]", "", "".join(c for c in s if not unicodedata.combining(c))).strip()


def texto_pantalla(src, dur):
    """Texto visible cada 0,5 s, agrupado en tramos {desde, hasta, texto, zona}."""
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    d = "/tmp/ocr"
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf", f"fps=1/{OCR_PASO},scale=720:-2",
                    "-q:v", "2", f"{d}/o_%05d.jpg"], check=True)
    tramos = []
    for k, f in enumerate(sorted(glob.glob(f"{d}/o_*.jpg"))):
        t = round(k * OCR_PASO, 1)
        res, _ = _ocr(f)
        alto = 1280
        try:
            from PIL import Image
            alto = Image.open(f).height
        except Exception:
            pass
        lineas = []
        for box, txt, score in (res or []):
            if float(score) < 0.6 or len(_norm(txt)) < 2:
                continue
            y = sum(p[1] for p in box) / 4
            h = max(p[1] for p in box) - min(p[1] for p in box)
            lineas.append((y, min(p[0] for p in box), h, txt.strip()))
        lineas.sort()
        filas = []  # palabras a la misma altura = misma línea, de izquierda a derecha
        for y, x, h, txt in lineas:
            if filas and abs(filas[-1][0] - y) < max(h, 12) * 0.6:
                filas[-1][1].append((x, txt))
            else:
                filas.append([y, [(x, txt)]])
        lineas = [(y, " ".join(t for _, t in sorted(ws))) for y, ws in filas]
        texto = " / ".join(x for _, x in lineas)
        zona = ""
        if lineas:
            y = sum(y for y, _ in lineas) / len(lineas) / alto
            zona = "arriba" if y < 0.33 else "centro" if y < 0.66 else "abajo"
        if not texto:
            continue
        if tramos and _norm(tramos[-1]["texto"]) == _norm(texto) and t - tramos[-1]["hasta"] <= OCR_PASO + 0.05:
            tramos[-1]["hasta"] = t
        else:
            tramos.append({"desde": t, "hasta": t, "texto": texto, "zona": zona})
    return tramos


def volumen(src):
    """Volumen (LUFS) por segundo, volumen total y silencios."""
    err = _ff(["-i", src, "-vn", "-af", "ebur128=peak=none", "-f", "null", "-"])
    por = {}
    for t, m in re.findall(r"t:\s*([\d.]+).*?M:\s*(-?[\d.]+)", err):
        por.setdefault(int(float(t)), []).append(float(m))
    seg = [round(sum(v) / len(v), 1) for _, v in sorted(por.items())]
    i = re.findall(r"I:\s*(-?[\d.]+) LUFS", err)
    sil = _ff(["-i", src, "-vn", "-af", "silencedetect=noise=-35dB:d=0.4", "-f", "null", "-"])
    ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", sil)]
    fin = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", sil)]
    silencios = [{"desde": round(max(a, 0), 1), "hasta": round(b, 1)} for a, b in zip(ini, fin)]
    return {"integrado_lufs": float(i[-1]) if i else None, "por_segundo": seg, "silencios": silencios}


def habla(palabras, dur):
    """palabras: [(inicio, fin, palabra)] de whisper."""
    if not palabras:
        return {"hay_voz": False, "palabras": 0}
    n = len(palabras)
    voz = sum(max(0, b - a) for a, b, _ in palabras)
    return {"hay_voz": True, "primera_palabra_s": round(palabras[0][0], 2), "palabras": n,
            "palabras_por_seg": round(n / max(dur, 0.1), 2),
            "palabras_por_seg_hablando": round(n / max(voz, 0.1), 2),
            "palabras_primeros_3s": sum(1 for a, _, _ in palabras if a < 3),
            "frase_primeros_3s": " ".join(w for a, _, w in palabras if a < 3).strip()}


def medir(src, dur, palabras):
    c = cortes(src)
    tp = texto_pantalla(src, dur)
    gancho = []
    for x in tp:
        if x["desde"] < 3 and (not gancho or _norm(gancho[-1]) != _norm(x["texto"])):
            gancho.append(x["texto"])
    planos = [b - a for a, b in zip([0] + c, c + [dur])]
    return {
        "cortes": c, "n_cortes": len(c),
        "primer_corte_s": c[0] if c else None,
        "cortes_por_10s": round(len(c) / max(dur, 0.1) * 10, 2),
        "plano_medio_s": round(sum(planos) / len(planos), 2),
        "plano_mas_largo_s": round(max(planos), 2),
        "texto_pantalla": tp,
        "primer_texto_s": tp[0]["desde"] if tp else None,
        "texto_gancho": " | ".join(gancho),
        "palabras_texto_gancho": len(" ".join(gancho).replace("/", " ").split()),
        "pct_tiempo_con_texto": round(min(100, sum(x["hasta"] - x["desde"] + OCR_PASO for x in tp) / max(dur, 0.1) * 100)),
        "habla": habla(palabras, dur),
        "volumen": volumen(src),
    }
