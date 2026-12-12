#!/usr/bin/env python3
"""
youtube_hat.py - Tam otomatik hat: KONU → başlık + senaryo → video → kapak → YouTube.

Ajanlar (her biri ücretsiz API geçiş mantığıyla, bkz. ucretsiz_api.py):
  1. Senarist ajanı   : başlık seçenekleri, kanca, konuşma metni, stok video arama kelimeleri
  2. Paketleme ajanı  : YouTube açıklaması, etiketler, kapak görseli istemi
  3. Kurgu/üretim     : MoneyPrinterTurbo API'si (ücretsiz edge-tts sesi + Pixabay/Coverr/Pexels görüntü + altyazı)
  4. Kapak            : Pollinations (ücretsiz)
  5. Yükleme ajanı    : youtube_yukle.py → --mod sor (onay ister) veya --mod otomatik

Ön koşul: MoneyPrinterTurbo çalışıyor olmalı (kur.py kur moneyprinterturbo, sonra `python main.py`).
Senaryoyu bu betik yazdığı için MoneyPrinterTurbo'da LLM ayarı gerekmez; yalnızca bir ücretsiz
stok video anahtarı yeterlidir. Varsayılan kaynak Pixabay (config.toml → pixabay_api_keys).
Diğerleri: --kaynak coverr (coverr_api_keys) veya --kaynak pexels (pexels_api_keys).

Örnek:
    python3 youtube_hat.py --konu "Evde barista kalitesinde kahve" --mod sor
    python3 youtube_hat.py --konu "..." --yatay --sure 90 --kanal ikinci --mod otomatik --gizlilik public
    python3 youtube_hat.py --konu "..." --yalniz-plan        # video üretmeden sadece metinleri göster
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ucretsiz_api import gorsel_uret, json_sor  # noqa: E402

CIKTI = Path.cwd() / "ciktilar"

SENARIST = """Sen deneyimli bir YouTube senaristisin. İzleyiciyi ilk 3 saniyede yakalarsın,
boş laf etmezsin, uydurma istatistik vermezsin. Konuşma dili doğal ve akıcıdır."""


def plan_yap(konu: str, dil: str, sure: int, kisa: bool) -> dict:
    kelime = int(sure * 2.4)
    print("🧠 Senarist ajanı çalışıyor…")
    plan = json_sor(
        f"""Konu: {konu}
Dil: {dil}
Format: {"YouTube Shorts (dikey, en fazla 60 sn)" if kisa else "YouTube videosu (yatay)"}
Hedef uzunluk: yaklaşık {kelime} kelimelik konuşma metni.

Şu JSON'u üret:
{{
  "basliklar": ["5 farklı başlık, her biri en fazla 60 karakter, merak uyandıran ama yanıltmayan"],
  "secilen_baslik": "en güçlü olanı",
  "kanca": "ilk cümle",
  "senaryo": "kanca dahil, sadece seslendirilecek düz metin; sahne notu, emoji, başlık yok",
  "arama_kelimeleri": ["stok video aramak için 6-8 adet İNGİLİZCE, somut, görsel anahtar kelime"]
}}""",
        SENARIST,
    )
    print("📦 Paketleme ajanı çalışıyor…")
    paket = json_sor(
        f"""Video başlığı: {plan['secilen_baslik']}
Senaryo: {plan['senaryo'][:1500]}
Dil: {dil}

Şu JSON'u üret:
{{
  "aciklama": "YouTube açıklaması: ilk 2 satır aramaya uygun özet, sonra 3-5 madde, sonda 3 hashtag",
  "etiketler": ["10-15 etiket"],
  "kapak_istemi": "küçük resim için İNGİLİZCE görsel istem; yazı içermesin, tek odak nesne, yüksek kontrast"
}}""",
        "Sen bir YouTube SEO ve paketleme uzmanısın.",
    )
    plan.update(paket)
    return plan


def mpt_video(api: str, plan: dict, kisa: bool, ses: str, anahtar: str = "", kaynak: str = "pixabay") -> str:
    """MoneyPrinterTurbo'ya iş gönderir, bitince video dosya adresini döndürür."""
    govde = {
        "video_subject": plan["secilen_baslik"],
        "video_script": plan["senaryo"],
        "video_terms": plan["arama_kelimeleri"],
        "video_aspect": "9:16" if kisa else "16:9",
        "video_source": kaynak,
        "voice_name": ses,
        "subtitle_enabled": True,
        "video_count": 1,
    }
    basliklar = {"Content-Type": "application/json"}
    if anahtar:
        basliklar["X-API-Key"] = anahtar
    req = urllib.request.Request(f"{api}/api/v1/videos", data=json.dumps(govde).encode(),
                                 headers=basliklar, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            gorev = json.loads(r.read())["data"]["task_id"]
    except OSError as h:
        sys.exit(f"MoneyPrinterTurbo'ya ulaşılamadı ({api}): {h}\n"
                 "Önce çalıştır:  cd ~/ajan-merkezi/araclar/moneyprinterturbo && python main.py")
    print(f"🎬 Video üretiliyor (görev {gorev}) — bu birkaç dakika sürebilir…")
    son = -1
    while True:
        time.sleep(10)
        q = urllib.request.Request(f"{api}/api/v1/tasks/{gorev}", headers=basliklar)
        with urllib.request.urlopen(q, timeout=30) as r:
            d = json.loads(r.read())["data"]
        ilerleme = int(d.get("progress", 0))
        if ilerleme != son:
            print(f"   %{ilerleme}")
            son = ilerleme
        if d.get("state") == -1:
            sys.exit("MoneyPrinterTurbo video üretemedi. Web arayüzünde (webui) günlüklere bak; "
                     f"çoğunlukla config.toml'da eksik {kaynak}_api_keys anahtarıdır.")
        if d.get("state") == 1 and d.get("videos"):
            adres = d["videos"][0]
            return adres if adres.startswith("http") else api + adres


def indir(adres: str, hedef: Path, anahtar: str = "") -> Path:
    basliklar = {"X-API-Key": anahtar} if anahtar else {}
    with urllib.request.urlopen(urllib.request.Request(adres, headers=basliklar), timeout=600) as r:
        hedef.write_bytes(r.read())
    return hedef


def main() -> int:
    p = argparse.ArgumentParser(description="Konudan YouTube videosuna tam otomatik hat.")
    p.add_argument("--konu", required=True)
    p.add_argument("--dil", default="Türkçe")
    p.add_argument("--sure", type=int, default=50, help="saniye (Shorts için ≤ 60)")
    p.add_argument("--yatay", action="store_true", help="16:9 uzun video (varsayılan: dikey Shorts)")
    p.add_argument("--ses", default="tr-TR-EmelNeural-Female", help="edge-tts sesi (erkek: tr-TR-AhmetNeural-Male)")
    p.add_argument("--kaynak", choices=("pixabay", "coverr", "pexels"),
                   default=os.environ.get("VIDEO_KAYNAGI", "pixabay"), help="stok video kaynağı")
    p.add_argument("--mpt", default="http://127.0.0.1:8080", help="MoneyPrinterTurbo API adresi")
    p.add_argument("--mpt-anahtar", default="", help="MoneyPrinterTurbo'da api_key ayarlıysa")
    p.add_argument("--mod", choices=("sor", "otomatik", "yukleme"), default="sor",
                   help="sor: yüklemeden önce onay | otomatik: direkt yükle | yukleme: hiç yükleme")
    p.add_argument("--kanal", default="ana")
    p.add_argument("--gizlilik", choices=("private", "unlisted", "public"), default="private")
    p.add_argument("--yalniz-plan", action="store_true", help="sadece başlık/senaryo/açıklama üret")
    a = p.parse_args()
    kisa = not a.yatay

    plan = plan_yap(a.konu, a.dil, a.sure, kisa)
    klasor = CIKTI / (time.strftime("%Y%m%d-%H%M%S-") + re.sub(r"[^\w]+", "-", a.konu.lower())[:40])
    klasor.mkdir(parents=True, exist_ok=True)
    bilgi = {"baslik": plan["secilen_baslik"], "aciklama": plan["aciklama"],
             "etiketler": plan["etiketler"], "konu": a.konu}
    (klasor / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    (klasor / "bilgi.json").write_text(json.dumps(bilgi, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nBaşlık seçenekleri:")
    for i, b in enumerate(plan["basliklar"], 1):
        print(f"  {i}. {b}{'   ← seçilen' if b == plan['secilen_baslik'] else ''}")
    print(f"\nKanca: {plan['kanca']}\nPlan kaydedildi: {klasor / 'plan.json'}")
    if a.yalniz_plan:
        return 0

    kapak = None
    try:
        print("🖼️  Kapak görseli üretiliyor (Pollinations)…")
        en, boy = (720, 1280) if kisa else (1280, 720)
        kapak = gorsel_uret(plan["kapak_istemi"], str(klasor / "kapak.jpg"), en, boy)
    except Exception as h:
        print(f"   kapak üretilemedi, atlanıyor: {h}")

    adres = mpt_video(a.mpt.rstrip("/"), plan, kisa, a.ses, a.mpt_anahtar, a.kaynak)
    video = indir(adres, klasor / "video.mp4", a.mpt_anahtar)
    print(f"✅ Video hazır: {video}")

    if a.mod == "yukleme":
        print(f"Yükleme atlandı. Sonra yüklemek için:\n  python3 betikler/youtube_yukle.py {video} "
              f"--bilgi {klasor / 'bilgi.json'} --mod sor")
        return 0
    from youtube_yukle import yukle

    yukle(str(video), bilgi["baslik"], bilgi["aciklama"], bilgi["etiketler"], a.gizlilik,
          a.kanal, a.mod, kapak, kisa=kisa)
    return 0


if __name__ == "__main__":
    sys.exit(main())
