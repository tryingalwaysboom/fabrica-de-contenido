"""Lee pendientes/urls.txt (una línea "id url") y deja transcripciones/<id>.json.
Corre en GitHub Actions: descarga el audio de TikTok con yt-dlp y lo transcribe con Whisper."""
import json, os, glob
import yt_dlp
from faster_whisper import WhisperModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "transcripciones")
MODEL = os.environ.get("WHISPER_MODEL", "small")
_model = None


def model():
    global _model
    if _model is None:
        _model = WhisperModel(MODEL, device="cpu", compute_type="int8")
    return _model


def save(vid, data):
    json.dump({"id": vid, **data}, open(os.path.join(OUT, vid + ".json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


def run(vid, url):
    for f in glob.glob(f"/tmp/{vid}.*"):
        os.remove(f)
    opts = {"format": "bestaudio/best", "outtmpl": f"/tmp/{vid}.%(ext)s", "quiet": True, "noplaylist": True,
            "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}]}
    with yt_dlp.YoutubeDL(opts) as y:
        info = y.extract_info(url, download=True)
    segs, inf = model().transcribe(f"/tmp/{vid}.m4a", beam_size=5, vad_filter=True)
    segs = [{"inicio": round(s.start, 1), "fin": round(s.end, 1), "texto": s.text.strip()} for s in segs]
    save(vid, {"url": url, "idioma": inf.language, "modelo": MODEL,
               "texto": " ".join(s["texto"] for s in segs), "segmentos": segs,
               "descripcion": info.get("description") or "",
               "musica": " – ".join(x for x in [info.get("track"), info.get("artist")] if x),
               "duracion": info.get("duration"),
               "tiktok": {k: info.get(k) for k in ("view_count", "like_count", "comment_count", "repost_count")}})
    print("ok", vid, len(segs), "segmentos")


def main():
    lines = open(os.path.join(ROOT, "pendientes", "urls.txt"), encoding="utf-8").read().split("\n")
    for line in lines:
        p = line.strip().split()
        if len(p) < 2 or os.path.exists(os.path.join(OUT, p[0] + ".json")):
            continue
        try:
            run(p[0], p[1])
        except Exception as e:
            save(p[0], {"url": p[1], "error": str(e)[:500]})
            print("error", p[0], e)


if __name__ == "__main__":
    main()
