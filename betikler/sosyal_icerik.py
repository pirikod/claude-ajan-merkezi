#!/usr/bin/env python3
"""
sosyal_icerik.py - Tek konudan birden çok platforma gönderi üretir (ücretsiz API geçişiyle).

Ajanlar:
  1. Strateji ajanı : hedef kitle, ana mesaj, ton
  2. Yazar ajanı    : her platformun kurallarına göre metin + hashtag (karakter sınırları kontrol edilir)
  3. Görsel ajanı   : Pollinations ile ücretsiz görsel (platform oranında)
  4. Onay           : --mod sor ile her gönderiyi gösterir, onaylananları kaydeder

Paylaşma: Çıktı klasöründeki gonderiler.json/.csv dosyasını Postiz'e (kur.py kur postiz) veya n8n'e
verebilirsin. Bu betik kendisi hiçbir hesaba paylaşım yapmaz.

Örnek:
    python3 sosyal_icerik.py --konu "Yeni kahve dükkanımız açıldı" --platform x,instagram,linkedin
    python3 sosyal_icerik.py --konu "..." --platform tiktok,facebook --gorselsiz --mod otomatik
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ucretsiz_api import gorsel_uret, json_sor  # noqa: E402

PLATFORMLAR = {
    "x":         {"ad": "X (Twitter)", "sinir": 280,  "oran": (1200, 675),  "kural": "tek vurucu cümle + en fazla 2 hashtag"},
    "instagram": {"ad": "Instagram",   "sinir": 2200, "oran": (1080, 1350), "kural": "ilk satır kanca, kısa paragraflar, sonda 8-15 hashtag, emoji ölçülü"},
    "linkedin":  {"ad": "LinkedIn",    "sinir": 3000, "oran": (1200, 627),  "kural": "profesyonel ton, kişisel deneyim, 3-5 hashtag, sonda soru"},
    "tiktok":    {"ad": "TikTok",      "sinir": 2200, "oran": (1080, 1920), "kural": "kısa açıklama + 3-5 trend hashtag; ayrıca 15-30 sn çekim senaryosu ver"},
    "facebook":  {"ad": "Facebook",    "sinir": 5000, "oran": (1200, 630),  "kural": "samimi, sohbet tonu, net çağrı"},
    "youtube":   {"ad": "YouTube Topluluk", "sinir": 1500, "oran": (1280, 720), "kural": "kısa duyuru veya anket sorusu"},
}


def main() -> int:
    p = argparse.ArgumentParser(description="Tek konudan çok platforma sosyal medya içeriği.")
    p.add_argument("--konu", required=True)
    p.add_argument("--platform", default="x,instagram,linkedin", help=",".join(PLATFORMLAR))
    p.add_argument("--dil", default="Türkçe")
    p.add_argument("--marka", default="", help="marka/kişi adı ve tonu (isteğe bağlı)")
    p.add_argument("--gorselsiz", action="store_true")
    p.add_argument("--mod", choices=("sor", "otomatik"), default="sor")
    a = p.parse_args()

    secilen = [x.strip() for x in a.platform.split(",") if x.strip() in PLATFORMLAR]
    if not secilen:
        sys.exit("Geçerli platform yok. Seçenekler: " + ", ".join(PLATFORMLAR))

    print("🧭 Strateji ajanı…")
    strateji = json_sor(
        f"Konu: {a.konu}\nMarka/ton: {a.marka or 'belirtilmedi'}\nDil: {a.dil}\n"
        '{"hedef_kitle": "...", "ana_mesaj": "tek cümle", "ton": "...", "cagri": "izleyiciden istenen eylem"}',
        "Sen bir sosyal medya stratejistisin. Uydurma rakam ve iddia kullanma.",
    )
    kurallar = "\n".join(f'- "{k}": {PLATFORMLAR[k]["ad"]}, en fazla {PLATFORMLAR[k]["sinir"]} karakter, '
                         f'{PLATFORMLAR[k]["kural"]}' for k in secilen)
    print("✍️  Yazar ajanı…")
    gonderiler = json_sor(
        f"Konu: {a.konu}\nStrateji: {json.dumps(strateji, ensure_ascii=False)}\nDil: {a.dil}\n\n"
        f"Her platform için gönderi yaz:\n{kurallar}\n\n"
        'JSON: {"<platform_kodu>": {"metin": "...", "gorsel_istemi": "İNGİLİZCE görsel istem, yazı içermesin", '
        '"cekim_senaryosu": "yalnızca tiktok için, yoksa boş"}}',
        "Sen her platformun dilini bilen bir metin yazarısın.",
    )

    klasor = Path.cwd() / "ciktilar" / (time.strftime("%Y%m%d-%H%M%S-sosyal-") +
                                       re.sub(r"[^\w]+", "-", a.konu.lower())[:30])
    klasor.mkdir(parents=True, exist_ok=True)
    onaylanan = []
    for kod in secilen:
        g = gonderiler.get(kod) or {}
        metin = (g.get("metin") or "").strip()
        if not metin:
            print(f"⚠️  {kod}: metin üretilemedi, atlandı")
            continue
        sinir = PLATFORMLAR[kod]["sinir"]
        if len(metin) > sinir:
            metin = metin[: sinir - 1].rsplit(" ", 1)[0] + "…"
        gorsel = ""
        if not a.gorselsiz and g.get("gorsel_istemi"):
            try:
                gorsel = gorsel_uret(g["gorsel_istemi"], str(klasor / f"{kod}.jpg"), *PLATFORMLAR[kod]["oran"])
            except Exception as h:
                print(f"   {kod}: görsel üretilemedi ({h})")
        print(f"\n━━━ {PLATFORMLAR[kod]['ad']} ({len(metin)}/{sinir}) ━━━\n{metin}")
        if g.get("cekim_senaryosu"):
            print(f"\n🎥 Çekim senaryosu: {g['cekim_senaryosu']}")
        if gorsel:
            print(f"🖼️  {gorsel}")
        if a.mod == "sor":
            s = input("\n[e] onayla  [d] metni düzenle  [h] atla > ").strip().lower()
            if s == "h":
                continue
            if s == "d":
                metin = input("Yeni metin: ").strip() or metin
        onaylanan.append({"platform": kod, "metin": metin, "gorsel": gorsel,
                          "cekim_senaryosu": g.get("cekim_senaryosu", "")})

    (klasor / "gonderiler.json").write_text(json.dumps(onaylanan, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(klasor / "gonderiler.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["platform", "metin", "gorsel", "cekim_senaryosu"])
        w.writeheader()
        w.writerows(onaylanan)
    print(f"\n✅ {len(onaylanan)} gönderi kaydedildi: {klasor}")
    print("Paylaşmak için Postiz (panel → Sosyal Medya → Çoklu Platform Planlayıcı) veya n8n kullanabilirsin.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
