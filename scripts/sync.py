"""Vuelca la base de datos de la app Fábrica de contenido al repo.

Uso: python3 scripts/sync.py videos.jsonl cerebro_actual.json cerebro_versiones.jsonl
Cada fichero es la salida de db_list / db_get (una línea JSON por documento,
con "id" y "data"), o un array JSON. Los que falten se ignoran.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = "https://claude.ai/artifact/2ogxA8bHF4QXEhpqE6YQrd"
SECS = [("formulas_ganadoras", "Fórmulas ganadoras"), ("ganchos", "Ganchos"),
        ("estructura_medio", "El medio del vídeo"), ("cierres", "Cierres"),
        ("por_que_comentan", "Por qué comentan"), ("por_que_guardan", "Por qué guardan"),
        ("por_que_comparten", "Por qué comparten"), ("antipatrones", "Lo que no funciona"),
        ("hipotesis", "Hipótesis por probar")]
REGLAS = {"ganchos.md": ["ganchos"], "estructura-medio.md": ["estructura_medio"],
          "cierres.md": ["cierres"], "por-que-comentan.md": ["por_que_comentan"],
          "por-que-guardan.md": ["por_que_guardan"], "por-que-comparten.md": ["por_que_comparten"],
          "antipatrones.md": ["antipatrones"], "hipotesis.md": ["hipotesis"]}


def load(path):
    if not path or not os.path.exists(path):
        return []
    txt = open(path, encoding="utf-8").read().strip()
    if not txt:
        return []
    if txt.startswith("["):
        rows = json.loads(txt)
    else:
        rows = [json.loads(l) for l in txt.splitlines() if l.strip().startswith("{")]
    out = []
    for r in rows:
        if "data" in r and isinstance(r["data"], dict):
            out.append({"id": r.get("id"), **r["data"]})
        elif "exists" in r or "docs" in r or "nextCursor" in r:
            continue
        else:
            out.append(r)
    return out

import unicodedata


def clean(t):
    t = re.sub(r"#\S+", " ", t or "")
    t = "".join(ch for ch in t if ch.isalnum() or ch in " .-_'¿?¡!")
    return re.sub(r"\s+", " ", t).strip()


def carpeta_cat(c):
    c = clean((c or "Sin categoría").replace(",", ""))
    return c[:40] or "Sin categoría"


def titulo3(v):
    au = v.get("audio") or {}
    for src in (v.get("titulo"), au.get("descripcion"), (v.get("estudio") or {}).get("resumen")):
        w = [x for x in re.split(r"\s+", clean(src)) if re.search(r"\w", x)]
        w = [x.strip("¿?¡!.'") for x in w if x.strip("¿?¡!.'")]
        if w:
            return " ".join(w[:3])
    return "sin título"


def nombre(v):
    cuenta = "@" + re.sub(r"[^\w.\-]", "", (v.get("cuenta") or "sin-cuenta").lstrip("@"))
    return f"{cuenta} - {titulo3(v)}"


def slug(s):
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", (s or "sin-cuenta").lstrip("@")).strip("-").lower()
    return s or "sin-cuenta"


def per1k(m, k):
    return round(m[k] / m["vistas"] * 1000, 2) if m.get(k) is not None and m.get("vistas") else None


def write(rel, txt):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(txt.rstrip() + "\n")


def items(lst, names):
    out = []
    for x in lst or []:
        ev = ", ".join(names.get(i, i) for i in x.get("evidencia") or [])
        out.append(f"- **{x.get('patron') or x.get('nombre')}** (fuerza {x.get('fuerza')}/10): {x.get('descripcion', '')}"
                   + (f"\n  - Visto en: {ev}" if ev else ""))
    return "\n".join(out) or "_(vacío)_"


def video_md(v):
    e, m = v.get("estudio") or {}, v.get("m") or {}
    g, d, c, en, p = (e.get(k) or {} for k in ("gancho", "desarrollo", "cierre", "engagement", "plantilla"))
    L = [f"# {v.get('cuenta') or 'Sin cuenta'} · {v.get('plat', '')} · {v.get('nicho', '')}", "",
         f"{e.get('resumen', '_Sin estudio todavía._')}", "",
         f"- Formato: {e.get('formato', '')}", f"- Emoción: {e.get('emocion_principal', '')}",
         f"- Disparadores: {', '.join(e.get('disparadores') or [])}", f"- Duración: {v.get('dur')} s",
         f"- Enlace: {v.get('enlace') or '—'}", ""]
    md = v.get("medidas") or {}
    if md.get("cortes") is not None:
        h = md.get("habla") or {}
        L += ["## Medido (exacto)", f"- Cortes: {md.get('n_cortes')} ({md.get('cortes_por_10s')} cada 10 s), primero a los {md.get('primer_corte_s')} s, plano medio {md.get('plano_medio_s')} s",
              f"- Texto en pantalla: primero a los {md.get('primer_texto_s')} s, {md.get('pct_tiempo_con_texto')}% del vídeo; gancho: «{md.get('texto_gancho', '')}»",
              f"- Habla: primera palabra a los {h.get('primera_palabra_s')} s, {h.get('palabras_por_seg_hablando')} palabras/s; 3 primeros s: «{h.get('frase_primeros_3s', '')}»",
              f"- Volumen: {(md.get('volumen') or {}).get('integrado_lufs')} LUFS, {len((md.get('volumen') or {}).get('silencios') or [])} silencios", ""]
    L += [
         f"## Gancho {g.get('segundos', '')} · {g.get('nota', '')}/10",
         f"- Técnica: {g.get('tecnica', '')}", f"- Se ve: {g.get('visual', '')}",
         f"- Texto: {g.get('texto_pantalla', '')}", f"- Por qué funciona: {g.get('por_que_funciona', '')}", "",
         "## Desarrollo", f"- Estructura: {d.get('estructura', '')}", f"- Cambios de plano: {d.get('cambios_plano', '')}",
         f"- Textos y animaciones: {d.get('textos_y_animaciones', '')}"]
    L += [f"- {t}" for t in d.get("trucos_retencion") or []]
    L += ["", "## Cierre", f"- Tipo: {c.get('tipo', '')}", f"- Loop: {c.get('loop', '')}",
          f"- CTA: {c.get('cta', '')}", f"- Por qué: {c.get('por_que', '')}", "", "## Segundo a segundo"]
    L += [f"- **{t.get('t')}** {t.get('pasa', '')}" + (f" — «{t.get('texto')}»" if t.get("texto") else "")
          + f" _({t.get('funcion', '')})_" for t in e.get("timeline") or []]
    L += ["", "## Por qué interactúan", f"- Comentan: {en.get('por_que_comentan', '')}",
          f"- Guardan: {en.get('por_que_guardan', '')}", f"- Comparten: {en.get('por_que_comparten', '')}",
          f"- Like: {en.get('por_que_like', '')}", f"- Métrica destacada: {en.get('metrica_destacada', '')}", "",
          "## Fórmula", f"**{e.get('formula', '')}**", "", f"- Gancho: {p.get('gancho', '')}",
          f"- Desarrollo: {p.get('desarrollo', '')}", f"- Cierre: {p.get('cierre', '')}", "", "## Aprendizajes"]
    L += [f"- {a}" for a in e.get("aprendizajes") or []]
    ce = v.get("coment_estudio") or {}
    if ce:
        L += ["", "## Comentarios", ce.get("por_que_comentan", ""), ""]
        L += [f"- **{t.get('tipo')}** {t.get('porcentaje', '')}: {t.get('descripcion', '')} — «{t.get('ejemplo', '')}»" for t in ce.get("tipos") or []]
        L += ["", "Qué los provoca:"] + [f"- **{d.get('momento')}** {d.get('que_lo_provoca', '')} — «{d.get('ejemplo', '')}»" for d in ce.get("detonantes") or []]
        L += ["", "Cómo provocarlos:"] + [f"- {x}" for x in ce.get("ideas") or []]
    L += ["", f"_Frente al cerebro:_ {e.get('vs_cerebro', '')}", "",
          f"Fotogramas: en la app ({len(v.get('hojas') or [])} hojas) → {APP}"]
    return "\n".join(L)


# Lo que tienen en común, medido (no opinado): misma definición que en la pestaña Cerebro de la app
NUM = [("Duración (s)", lambda v, d: v.get("dur")),
       ("Primer cambio de plano (s)", lambda v, d: d.get("primer_corte_s")),
       ("Cortes por cada 10 s", lambda v, d: d.get("cortes_por_10s")),
       ("Duración media de un plano (s)", lambda v, d: d.get("plano_medio_s")),
       ("Plano más largo (s)", lambda v, d: d.get("plano_mas_largo_s")),
       ("Primer texto en pantalla (s)", lambda v, d: d.get("primer_texto_s")),
       ("Palabras de texto en los 3 primeros s", lambda v, d: d.get("palabras_texto_gancho")),
       ("% del vídeo con texto en pantalla", lambda v, d: d.get("pct_tiempo_con_texto")),
       ("Primera palabra hablada (s)", lambda v, d: (d.get("habla") or {}).get("primera_palabra_s")),
       ("Palabras habladas en los 3 primeros s", lambda v, d: (d.get("habla") or {}).get("palabras_primeros_3s")),
       ("Palabras por segundo al hablar", lambda v, d: (d.get("habla") or {}).get("palabras_por_seg_hablando")),
       ("Volumen total (LUFS)", lambda v, d: (d.get("volumen") or {}).get("integrado_lufs"))]
SINO = [("Texto en pantalla antes de 1 s", lambda v, d: d.get("primer_texto_s") is not None and d["primer_texto_s"] < 1),
        ("Cambio de plano antes de 2 s", lambda v, d: d.get("primer_corte_s") is not None and d["primer_corte_s"] < 2),
        ("Habla antes de 1 s", lambda v, d: ((d.get("habla") or {}).get("primera_palabra_s") or 99) < 1),
        ("Tiene voz", lambda v, d: bool((d.get("habla") or {}).get("hay_voz"))),
        ("Texto en pantalla más de la mitad del vídeo", lambda v, d: (d.get("pct_tiempo_con_texto") or 0) >= 50),
        ("Ningún plano dura más de 5 s", lambda v, d: (d.get("plano_mas_largo_s") or 99) <= 5),
        ("Sin silencios (pausas de 0,4 s o más)", lambda v, d: not (d.get("volumen") or {}).get("silencios")),
        ("Dura más de 61 s", lambda v, d: (v.get("dur") or 0) > 61),
        ("Texto del gancho en el centro", lambda v, d: (d.get("texto_pantalla") or [{}])[0].get("zona") == "centro"),
        ("Texto del gancho arriba", lambda v, d: (d.get("texto_pantalla") or [{}])[0].get("zona") == "arriba")]


def pct(xs, q):
    xs = sorted(xs); k = (len(xs) - 1) * q; i = int(k)
    return xs[i] if i + 1 >= len(xs) else xs[i] + (xs[i + 1] - xs[i]) * (k - i)


def fmt(x):
    return f"{x:.1f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def estadisticas(videos):
    med = [(v, v["medidas"]) for v in videos if isinstance(v.get("medidas"), dict) and "cortes" in v["medidas"]]
    n = len(med)
    L = ["# Lo que tienen en común (medido)", "",
         f"Medido sin IA en {n} de {len(videos)} vídeos completos: cortes de plano, texto en pantalla (OCR), habla y volumen.", ""]
    if not n:
        return "\n".join(L + ["_Aún no hay vídeos medidos._"])
    sino = []
    for t, f in SINO:
        k = sum(1 for v, d in med if f(v, d))
        sino.append((k / n, t, k))
    L += ["## Rasgos comunes", "", "| Rasgo | Vídeos | % |", "|---|---|---|"]
    L += [f"| {'**' + t + '**' if r >= 0.7 else t} | {k}/{n} | {round(r * 100)}% |" for r, t, k in sorted(sino, reverse=True)]
    L += ["", "En negrita: lo cumple el 70% o más.", "", "## Números", "",
          "| Medida | Mediana | La mitad está entre |", "|---|---|---|"]
    for t, f in NUM:
        xs = [float(x) for x in (f(v, d) for v, d in med) if isinstance(x, (int, float))]
        if xs:
            L.append(f"| {t} | {fmt(pct(xs, .5))} | {fmt(pct(xs, .25))} – {fmt(pct(xs, .75))} |")
    return "\n".join(L)


def main(a):
    videos = load(a[0] if len(a) > 0 else None)
    cer = (load(a[1] if len(a) > 1 else None) or [None])[0]
    vers = load(a[2] if len(a) > 2 else None)
    names = {v["id"]: v.get("cuenta") or v["id"] for v in videos}
    todos, videos = videos, [v for v in videos if v.get("completo")]  # al repo solo van los vídeos completos
    usados, rutas = set(), {}
    for v in sorted(videos, key=lambda v: v.get("creado") or ""):
        cat, base = carpeta_cat(v.get("categoria") or (v.get("estudio") or {}).get("categoria")), nombre(v)
        r, n = f"videos/{cat}/{base}", 2
        while r.lower() in usados:
            r, n = f"videos/{cat}/{base} ({n})", n + 1
        usados.add(r.lower()); rutas[v["id"]] = r
    for v in videos:
        base = rutas[v["id"]]
        m = v.get("m") or {}
        write(base + "/metricas.json", json.dumps({
            "id": v["id"], "cuenta": v.get("cuenta"), "categoria": v.get("categoria"), "titulo": v.get("titulo") or (v.get("audio") or {}).get("descripcion"), "plataforma": v.get("plat"), "nicho": v.get("nicho"),
            "enlace": v.get("enlace"), "duracion_s": v.get("dur"), "creado": v.get("creado"),
            "estado": v.get("estado"), **{k: m.get(k) for k in ("vistas", "likes", "coment", "compart", "guard", "segu")},
            "por_1000_vistas": {k: per1k(m, k) for k in ("likes", "coment", "compart", "guard")}},
            ensure_ascii=False, indent=2))
        write(base + "/estudio.md", video_md(v))
        au = v.get("audio") or {}
        if au.get("segmentos") or v.get("trans"):
            write(base + "/transcripcion.md", "# Audio\n" + (f"Música: {au.get('musica')}\n\n" if au.get("musica") else "")
                  + (f"Descripción: {au.get('descripcion')}\n\n" if au.get("descripcion") else "")
                  + "\n".join(f"- **{s['inicio']}s** {s['texto']}" for s in au.get("segmentos") or [])
                  + (f"\n\n## Notas\n{v['trans']}" if v.get("trans") else ""))
    if cer:
        hdr = f"_Cerebro v{cer.get('version')} · {cer.get('n_videos')} vídeos · {cer.get('actualizado')}_\n"
        write("cerebro/formulas-ganadoras.md", f"# Fórmulas ganadoras\n{hdr}\n{cer.get('resumen', '')}\n\n"
              + "\n\n".join(f"## {t}\n{items(cer.get(k), names)}" for k, t in SECS)
              + f"\n\n## Último cambio\n{cer.get('cambios', '')}")
        for fn, keys in REGLAS.items():
            t = dict(SECS)[keys[0]]
            write("reglas/" + fn, f"# {t}\n{hdr}\n" + items(cer.get(keys[0]), names))
    for c in vers:
        write(f"historial/v{int(c.get('version', 0)):04d}.md",
              f"# Cerebro v{c.get('version')} · {c.get('actualizado')} · {c.get('modo')}\n\n"
              f"{c.get('cambios', '')}\n\n{c.get('resumen', '')}")
    write("cerebro/en-comun-medido.md", estadisticas(videos))
    # Cerebros por categoría y lo medido de cada categoría
    cats = load(a[3] if len(a) > 3 else None)
    porc = {}
    for v in videos:
        porc.setdefault(v.get("categoria") or (v.get("estudio") or {}).get("categoria") or "Sin categoría", []).append(v)
    for cat, vs in porc.items():
        base = "cerebro/categorias/" + carpeta_cat(cat)
        write(base + "/en-comun-medido.md", estadisticas(vs).replace("# Lo que tienen en común (medido)", f"# {cat}: lo que tienen en común (medido)", 1))
    for c in cats:
        cat = c.get("categoria") or c["id"]
        hdr = f"_Cerebro de {cat} v{c.get('version')} · {c.get('n_videos')} vídeos · {c.get('actualizado')}_\n"
        write("cerebro/categorias/" + carpeta_cat(cat) + "/formulas.md", f"# {cat}\n{hdr}\n{c.get('resumen', '')}\n\n"
              + (f"**Frente al general:** {c.get('vs_general')}\n\n" if c.get("vs_general") else "")
              + "\n\n".join(f"## {t}\n{items(c.get(k), names)}" for k, t in SECS))
    # Borrados: lo que ya no está en la app sale también del repo
    ids = {v["id"] for v in todos}
    if ids:  # si la lectura vino vacía no se borra nada, por seguridad
        import shutil, glob
        esperadas = {os.path.join(ROOT, r) for r in rutas.values()}
        for d in glob.glob(os.path.join(ROOT, "videos", "*")) + glob.glob(os.path.join(ROOT, "videos", "*", "*")):
            if os.path.isdir(d) and d not in esperadas and not any(e.startswith(d + os.sep) for e in esperadas):
                shutil.rmtree(d); print("borrado", os.path.relpath(d, ROOT))
        completos = {v["id"] for v in todos if v.get("completo")}
        for d in glob.glob(os.path.join(ROOT, "procesados", "*")):
            sin_medidas = {v["id"] for v in todos if not v.get("medidas")}
            if os.path.basename(d) in sin_medidas and os.path.exists(os.path.join(d, "medidas.json")):
                continue  # medidas recién calculadas que aún no están en la app
            if os.path.isdir(d) and (os.path.basename(d) not in ids or os.path.basename(d) in completos):
                shutil.rmtree(d); print("borrado procesado", os.path.basename(d))
        con_hojas = {v["id"] for v in todos if v.get("hojas") and v.get("completo")}
        for f in glob.glob(os.path.join(ROOT, "procesados", "*", "*.jpg")):
            if os.path.basename(os.path.dirname(f)) in con_hojas:
                os.remove(f)  # vídeo completo y fotogramas en la app: no engordar el repo
        q = os.path.join(ROOT, "pendientes", "urls.txt")
        if os.path.exists(q):
            keep = [l for l in open(q, encoding="utf-8").read().splitlines() if l.split()[:1] and l.split()[0] in ids]
            open(q, "w", encoding="utf-8").write("\n".join(keep) + ("\n" if keep else ""))
    porcat = {}
    for v in videos:
        porcat.setdefault(carpeta_cat(v.get("categoria") or (v.get("estudio") or {}).get("categoria")), []).append(v)
    out = ["# Vídeos estudiados", "", f"{len(videos)} vídeos completos en {len(porcat)} categorías.", ""]
    for cat in sorted(porcat, key=lambda c: -len(porcat[c])):
        out += [f"## {cat} ({len(porcat[cat])})", "", "| Vídeo | Vistas | Com/1K | Guard/1K | Compart/1K | Gancho |", "|---|---|---|---|---|---|"]
        for v in sorted(porcat[cat], key=lambda v: -((v.get("m") or {}).get("vistas") or 0)):
            m = v.get("m") or {}
            link = rutas[v["id"]][len("videos/"):].replace(" ", "%20").replace("(", "%28").replace(")", "%29")
            out.append(f"| [{os.path.basename(rutas[v['id']])}]({link}/estudio.md) | {m.get('vistas')} | {per1k(m, 'coment')} | "
                       f"{per1k(m, 'guard')} | {per1k(m, 'compart')} | {((v.get('estudio') or {}).get('gancho') or {}).get('nota', '')} |")
        out.append("")
    write("videos/INDICE.md", "\n".join(out))
    print(f"{len(videos)} vídeos · cerebro v{cer.get('version') if cer else 0} · {len(vers)} versiones")


if __name__ == "__main__":
    main(sys.argv[1:])
