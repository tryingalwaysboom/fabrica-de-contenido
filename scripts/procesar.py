"""Procesa cada línea "id url" de pendientes/urls.txt y deja procesados/<id>/:
datos.json (cuenta, métricas, descripción, música, transcripción con tiempos),
hoja-01..04.jpg (fotogramas 0-3 s cada 0,5 s y luego cada segundo, con el segundo marcado) y portada.jpg.
Corre en GitHub Actions con yt-dlp, ffmpeg, Pillow y faster-whisper."""
import glob, json, os, shutil, subprocess
import yt_dlp
from PIL import Image, ImageDraw, ImageFont
from faster_whisper import WhisperModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "procesados")
MODEL = os.environ.get("WHISPER_MODEL", "small")
W, C, R, MAXF = 240, 4, 4, 64
_m = None
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
except Exception:
    FONT = ImageFont.load_default()


def model():
    global _m
    if _m is None:
        _m = WhisperModel(MODEL, device="cpu", compute_type="int8")
    return _m


def times(d):
    ts = [round(t * 0.5, 2) for t in range(0, int(min(3, d - 0.05) / 0.5) + 1)]
    step = 1
    while (d - 3) / step > MAXF - len(ts) - 1:
        step += 1
    t = 4
    while t < d - 0.1:
        ts.append(t); t += step
    if d > 3.5:
        ts.append(round(d - 0.1, 2))
    return ts


def frame(src, t, w):
    tmp = f"/tmp/f_{t}.jpg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1",
                    "-vf", f"scale={w}:-2", tmp], check=True)
    im = Image.open(tmp).convert("RGB"); os.remove(tmp); return im


def label(t):
    return (f"{t:.1f}" if t % 1 else f"{int(t)}") + "s"


def run(vid, url):
    d_out = os.path.join(OUT, vid)
    shutil.rmtree(d_out, ignore_errors=True); os.makedirs(d_out)
    for f in glob.glob(f"/tmp/{vid}.*"):
        os.remove(f)
    with yt_dlp.YoutubeDL({"format": "best[ext=mp4]/best", "outtmpl": f"/tmp/{vid}.%(ext)s",
                           "quiet": True, "noplaylist": True}) as y:
        info = y.extract_info(url, download=True)
    src = glob.glob(f"/tmp/{vid}.*")[0]
    dur = float(info.get("duration") or subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
        capture_output=True, text=True).stdout.strip())
    ts = times(dur)
    frame(src, min(0.5, dur / 2), 360).save(os.path.join(d_out, "portada.jpg"), quality=82)
    hojas = []
    for n, i in enumerate(range(0, len(ts), C * R), 1):
        part = ts[i:i + C * R]
        ims = [frame(src, t, W) for t in part]
        H = ims[0].height
        sheet = Image.new("RGB", (W * C, H * ((len(ims) + C - 1) // C)), "black")
        dr = ImageDraw.Draw(sheet)
        for k, (im, t) in enumerate(zip(ims, part)):
            x, y = (k % C) * W, (k // C) * H
            sheet.paste(im, (x, y))
            dr.rectangle([x, y, x + 64, y + 26], fill=(0, 0, 0))
            dr.text((x + 6, y + 4), label(t), fill=(230, 245, 200), font=FONT)
        name = f"hoja-{n:02d}.jpg"
        sheet.save(os.path.join(d_out, name), quality=78)
        hojas.append({"file": name, "desde": part[0], "hasta": part[-1]})
    segs, inf = model().transcribe(src, beam_size=5, vad_filter=True)
    segs = [{"inicio": round(s.start, 1), "fin": round(s.end, 1), "texto": s.text.strip()} for s in segs]
    g = lambda k: info.get(k)
    datos = {"id": vid, "url": url, "cuenta": "@" + (g("uploader") or g("channel") or "").lstrip("@"),
             "duracion": round(dur, 2), "ancho": g("width"), "alto": g("height"), "frames": len(ts),
             "hojas": hojas, "portada": "portada.jpg",
             "m": {"vistas": g("view_count"), "likes": g("like_count"), "coment": g("comment_count"),
                   "compart": g("repost_count"), "guard": g("save_count")},
             "audio": {"url": url, "idioma": inf.language, "modelo": MODEL,
                       "texto": " ".join(s["texto"] for s in segs), "segmentos": segs,
                       "descripcion": g("description") or "",
                       "musica": " – ".join(x for x in [g("track"), g("artist")] if x)}}
    json.dump(datos, open(os.path.join(d_out, "datos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", vid, datos["cuenta"], len(ts), "fotogramas", len(segs), "segmentos")


def main():
    for line in open(os.path.join(ROOT, "pendientes", "urls.txt"), encoding="utf-8").read().splitlines():
        p = line.strip().split()
        if len(p) < 2 or os.path.exists(os.path.join(OUT, p[0], "datos.json")):
            continue
        try:
            run(p[0], p[1])
        except Exception as e:
            os.makedirs(os.path.join(OUT, p[0]), exist_ok=True)
            json.dump({"id": p[0], "url": p[1], "error": str(e)[:500]},
                      open(os.path.join(OUT, p[0], "datos.json"), "w", encoding="utf-8"), ensure_ascii=False)
            print("error", p[0], e)


if __name__ == "__main__":
    main()
