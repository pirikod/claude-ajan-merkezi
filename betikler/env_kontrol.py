#!/usr/bin/env python3
"""
env_kontrol.py - .env dosyanı kontrol eder ve eksikleri tamamlar.

    python3 betikler/env_kontrol.py          # kontrol et + eksik satırları ekle
    python3 betikler/env_kontrol.py --kuru   # sadece göster, hiçbir şeyi değiştirme

Ne yapar:
  • .env yoksa .env.ornek'ten oluşturur.
  • .env.ornek'te olup .env'de olmayan satırları (ör. PIXABAY_API_KEY, VIDEO_KAYNAGI) SONA ekler.
    Var olan anahtarlarına asla dokunmaz; önce .env.yedek olarak yedekler.
  • Yanlış yazılmış adları yakalar (ör. PIXBAY_API_KEY → PIXABAY_API_KEY) ve değeri doğru ada taşır.
  • Hangi anahtarın dolu/boş olduğunu gösterir — değerleri ASLA ekrana yazmaz.
  • Sık hataları uyarır: tırnak/boşluk, eşittir etrafında boşluk, örnek metin bırakılmış olması.
  • MoneyPrinterTurbo kuruluysa onun config.toml dosyasındaki stok video ayarını da .env'e göre düzeltir.
"""
from __future__ import annotations

import difflib
import os
import re
import shutil
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
ENV, ORNEK = KOK / ".env", KOK / ".env.ornek"
MPT = Path(os.environ.get("AJAN_KLASOR", Path.home() / "ajan-merkezi" / "araclar")) / "moneyprinterturbo"
SATIR = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$")


def deger(ham: str) -> str:
    v = ham.strip()
    if v[:1] in ('"', "'") and v[1:].find(v[0]) >= 0:
        return v[1:1 + v[1:].find(v[0])]
    return ("" if v.startswith("#") else v.split(" #", 1)[0]).strip()


def oku(dosya: Path) -> list[tuple[str, str, str]]:
    """(ad, değer, ham satır) listesi; yorum ve boş satırlar ad='' ile."""
    sonuc = []
    for satir in dosya.read_text(encoding="utf-8-sig").splitlines():
        m = SATIR.match(satir)
        sonuc.append((m.group(1), deger(m.group(2)), satir) if m else ("", "", satir))
    return sonuc


def mpt_ayarla(env: dict[str, str], kuru: bool) -> None:
    toml = MPT / "config.toml"
    if not MPT.exists():
        print("\nℹ️  MoneyPrinterTurbo henüz kurulu değil (kurunca bu betiği tekrar çalıştır).")
        return
    if not toml.exists():
        ornek = MPT / "config.example.toml"
        if not ornek.exists():
            return
        print(f"\n🛠  {toml.name} yok → config.example.toml'dan oluşturuluyor")
        if not kuru:
            shutil.copy(ornek, toml)
    metin = toml.read_text(encoding="utf-8") if toml.exists() else (MPT / "config.example.toml").read_text(encoding="utf-8")
    kaynak = env.get("VIDEO_KAYNAGI") or "pixabay"
    degisti = []
    yeni = re.sub(r'(?m)^video_source\s*=\s*"[^"]*"', f'video_source = "{kaynak}"', metin, count=1)
    if yeni != metin:
        degisti.append(f'video_source = "{kaynak}"')
    for ad in ("pixabay", "coverr", "pexels"):
        anahtar = env.get(f"{ad.upper()}_API_KEY", "")
        if not anahtar:
            continue
        desen = rf"(?m)^{ad}_api_keys\s*=\s*\[[^\]]*\]"
        if re.search(desen, yeni) and f'"{anahtar}"' not in yeni:
            yeni = re.sub(desen, f'{ad}_api_keys = ["{anahtar}"]', yeni, count=1)
            degisti.append(f"{ad}_api_keys (anahtar .env'den)")
    if degisti:
        print("\n🎬 MoneyPrinterTurbo config.toml güncellendi: " + ", ".join(degisti))
        if not kuru:
            shutil.copy(toml, toml.with_suffix(".toml.yedek"))
            toml.write_text(yeni, encoding="utf-8")
    else:
        print("\n🎬 MoneyPrinterTurbo config.toml stok video ayarı zaten doğru.")


def main() -> int:
    kuru = "--kuru" in sys.argv
    if not ORNEK.exists():
        sys.exit(".env.ornek bulunamadı — önce `git pull` yap.")
    if not ENV.exists():
        print("📄 .env yoktu → .env.ornek'ten oluşturuldu.")
        if not kuru:
            shutil.copy(ORNEK, ENV)
        else:
            return 0

    ornek = [s for s in oku(ORNEK) if s[0]]
    ornek_adlar = [a for a, _, _ in ornek]
    mevcut = oku(ENV)
    adlar = {a: v for a, v, _ in mevcut if a}
    uyari, tasinan, yanlis = [], {}, set()

    # Yanlış yazılmış adlar → doğru ada taşı
    for a, v, ham in mevcut:
        if a and a not in ornek_adlar:
            yakin = difflib.get_close_matches(a.upper(), ornek_adlar, n=1, cutoff=0.75)
            if yakin and not adlar.get(yakin[0]):
                tasinan[yakin[0]] = v
                yanlis.add(a)
                uyari.append(f"'{a}' büyük olasılıkla '{yakin[0]}' olmalı → değeri doğru ada taşındı")
            elif not yakin:
                uyari.append(f"'{a}' tanınmayan bir ad (sorun değilse yok say)")
        if a and re.match(r"^\s*\w+\s+=|^\s*\w+=\s+\S", ham) and v:
            uyari.append(f"{a}: '=' etrafındaki boşluklar sorun değil, otomatik temizleniyor")
        if a and v and (" " in v or v.lower() in ("senin_anahtarın", "senin_anahtarin", "anahtar", "xxx")):
            uyari.append(f"{a}: değer boşluk içeriyor ya da örnek metin kalmış — anahtarı tekrar kopyala")

    eksik = [s for s in ornek if s[0] not in adlar]
    cikti = []
    for a, v, ham in mevcut:
        if a in yanlis:
            cikti.append(f"# (yanlış ad, düzeltildi) {a}=...")
        elif a in tasinan:
            cikti.append(f"{a}={tasinan.pop(a)}")
        else:
            cikti.append(ham)
    ekle = []
    for a, v, ham in eksik:
        if a in tasinan:
            ekle.append(f"{a}={tasinan.pop(a)}")
        else:
            ekle.append(ham)
    if ekle:
        cikti += ["", "# --- env_kontrol.py tarafından eklendi ---"] + ekle

    if not kuru and cikti != [h for _, _, h in mevcut]:
        shutil.copy(ENV, KOK / ".env.yedek")
        ENV.write_text("\n".join(cikti) + "\n", encoding="utf-8")

    son = {a: v for a, v, _ in (oku(ENV) if not kuru else mevcut) if a}
    print("\n🔑 .env durumu (değerler gösterilmez):")
    for a in ornek_adlar:
        v = son.get(a, "")
        isaret = "🟢" if v else "⚪"
        ek = f" = {v}" if a in ("VIDEO_KAYNAGI", "API_SIRASI") and v else (f" (dolu, {len(v)} karakter)" if v else " boş")
        print(f"   {isaret} {a}{ek}")
    if ekle:
        print(f"\n➕ Eklenen satırlar: {', '.join(s.split('=')[0] for s in ekle)}" + ("  (kuru çalıştırma: yazılmadı)" if kuru else "  (yedek: .env.yedek)"))
    for u in uyari:
        print(f"⚠️  {u}")

    llm = [a for a in ("GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "CEREBRAS_API_KEY", "MISTRAL_API_KEY") if son.get(a)]
    stok = [a for a in ("PIXABAY_API_KEY", "COVERR_API_KEY", "PEXELS_API_KEY") if son.get(a)]
    kaynak = son.get("VIDEO_KAYNAGI") or "pixabay"
    print("\n📋 Sonuç:")
    print(f"   Yapay zekâ (metin): {'✅ ' + str(len(llm)) + ' anahtar' if llm else '❌ yok → en az GEMINI_API_KEY ekle: https://aistudio.google.com/apikey (Pollinations/Ollama yine de denenir)'}")
    print(f"   Stok video        : {'✅ ' + ', '.join(stok) if stok else '❌ yok → PIXABAY_API_KEY ekle: https://pixabay.com/api/docs/'}")
    if stok and not son.get(f"{kaynak.upper()}_API_KEY"):
        print(f"   ⚠️  VIDEO_KAYNAGI={kaynak} ama {kaynak.upper()}_API_KEY boş → VIDEO_KAYNAGI'yı "
              f"{stok[0].split('_')[0].lower()} yap")
    mpt_ayarla(son, kuru)
    print("\nSıradaki adım:  python3 betikler/ucretsiz_api.py --test")
    return 0


if __name__ == "__main__":
    sys.exit(main())
