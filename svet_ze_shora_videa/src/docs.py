"""Vygeneruje produkční manifest, scénáře s časováním a storyboardy přímo z časové osy videí.
python3 docs.py  -> docs/manifest.json, docs/scenare_a_storyboardy.md, docs/voiceover_skripty.md
"""
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import A, NBSP

STORY = {
    "01": "Animované městečko: všechny cedule se otočí k nebi, lidé (i pes) ukazují nahoru, na náměstí vyroste obří šipka. "
          "Mapa: auta jezdí nesmyslné kličky ke střeše s QR. QR moduly se rozpadnou na pixely skutečného záběru.",
    "02": "Papírová mapa na stole se sama skládá do 3D: silnice se zvednou, domy vyrostou, řeka se změní ve stuhu, "
          "mapa je model na stole (hrnek = měřítko). Spadne značka, kamera k ní najede a z její hlavičky se otevře okno do krajiny.",
    "03": "Hotel se schovává před hostem – za stromy, domy, kopec. Cedule se točí, host s kufrem chodí dokola. "
          "Kamera vystoupá nad stromy, střecha hotelu se rozsvítí a její dlaždice se otočí na skutečný záběr.",
    "04": "Pohled shora na alej: stín auta žije vlastním životem – předjede auto, zaparkuje, kam auto ještě nedojelo, "
          "uteče po klikaté stopě. Zastaví se a roztáhne přes obraz, radiální stíračka odhalí skutečné červené auto v aleji.",
    "05": "Fotograf nedokáže vyfotit dům: na displeji jsou jen dveře. Couvá přes ulici, park, půl města, dům jako by rostl. "
          "Pohled shora: celý dům i pozemek se vejdou, ostření a spoušť foťáku = reálná fotka.",
    "06": "Turistovi utíká horizont, krajina se mění při každém otočení, kompas ukazuje všude. Mapa roste přes celou obrazovku "
          "a změní se v krajinu z ptačí perspektivy. Kompas dopadne, střelka ukáže nahoru, iris z ciferníku do záběru nad mraky.",
    "07": "Na prázdné podložce se samo staví z barevných kostek, přibude cesta, parkoviště, stromy. Oddálení: je to model na stole. "
          "Dosedne poslední kostka, obraz zaplní kostky shora a ty odletí – pod nimi je skutečný areál.",
    "08": "Svatební hosté mají vytvořit srdce. Ze země paráda, shora brambora. Přicházejí další hosté, tvar se mění, až z velké "
          "výšky tvoří funkční QR. Hosté-tečky se zvětší v okna do reálných záběrů akce.",
    "09": "Město jako desková hra: kostka, figurka hodí šestkou a skončí na poli ZPÁTKY NA START. Plán se točí a skládá, "
          "pak se otočí jako karta a na rubu je skutečné město při soumraku.",
    "10": "Hledáček kamery: záběr na rozhlednu pořád něco kazí – list, strom, cedule OBJÍŽĎKA, roh budovy, obří květina, náklon. "
          "Kamera se zvedne nad všechny překážky a obloha se rozpixeluje do skutečného záběru z dronu.",
}


def fmt(t):
    return f"{t:05.2f}"


def main():
    man = {}
    md = ["# Scénáře, časování a storyboardy\n",
          "Vygenerováno z jediného zdroje časování (`src/stories/vXX.py` + délky skutečně namluvených vět). "
          "Časy jsou v sekundách od začátku videa.\n"]
    vo = ["# Finální voiceovery (česky)\n",
          "Hlas: Piper TTS, model `cs_CZ-jirka-medium` (lokální syntéza, dataset CC0). "
          "Časy = kdy věta skutečně zazní ve videu.\n"]
    for i in [f"{k:02}" for k in range(1, 11)]:
        v = importlib.import_module(f"stories.v{i}").build()
        v.plan()
        beats = []
        for b in v.beats:
            st = v.starts[b.name]
            beats.append(dict(beat=b.name, scene=b.scene, start=round(st, 2), end=round(st + v.durs[b.name], 2),
                              voiceover=b.vo, sfx=[[round(x[0], 2), x[1]] for x in b.sfx]))
        caps = [dict(start=round(c[0], 2), end=round(c[1], 2), text=c[2].replace(NBSP, " ")) for c in v.captions]
        m = v.meta
        man[i] = dict(id=i, slug=v.slug, title=v.title, file=f"final/{i}_{v.slug}.mp4", duration=round(v.total, 2),
                      idea=STORY[i], accent=v.accent, music=v.music_style, reveal_at=round(v.starts[m["reveal_beat"]], 2),
                      cta_at=round(v.starts[m["cta_beat"]], 2), real_clips=m["clips"], thumbnail_title=m["thumb_title"],
                      alt_hook=m["alt_hook"], post=m["post"], hashtags=m["tags"], beats=beats, captions=caps,
                      qr_target="https://svetzeshora.cz/" if m.get("qr") else None)
        md.append(f"\n## {i} — {v.title}\n")
        md.append(f"**Nápad:** {STORY[i]}\n")
        md.append(f"**Délka:** {v.total:.2f} s · **Zvrat/QR přechod:** {v.starts[m['reveal_beat']]:.2f} s · "
                  f"**CTA:** od {v.starts[m['cta_beat']]:.2f} s\n")
        md.append("| čas | beat | scéna / obraz | voiceover | zvuky |\n|---|---|---|---|---|")
        for b in beats:
            md.append(f"| {fmt(b['start'])}–{fmt(b['end'])} | {b['beat']} | {b['scene']} | {b['voiceover'] or '—'} | "
                      f"{', '.join(f'{x[1]}@{x[0]}' for x in b['sfx']) or '—'} |")
        md.append(f"\nKontaktní arch skutečného renderu: `contact_sheets/{i}_{v.slug}_contact.jpg`\n")
        vo.append(f"\n## {i} — {v.title}\n")
        for b in beats:
            if b["voiceover"]:
                vo.append(f"- `{fmt(b['start'])}` {b['voiceover']}")
        words = sum(len(b["voiceover"].split()) for b in beats if b["voiceover"])
        vo.append(f"\n*{words} slov, {v.total:.1f} s videa.* Alternativní hook (A/B): „{m['alt_hook']}“\n")
        for cl in v.clips.values():
            cl.close()
    os.makedirs(A("docs"), exist_ok=True)
    json.dump(man, open(A("docs/manifest.json"), "w"), ensure_ascii=False, indent=1)
    open(A("docs/scenare_a_storyboardy.md"), "w").write("\n".join(md) + "\n")
    open(A("docs/voiceover_skripty.md"), "w").write("\n".join(vo) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
