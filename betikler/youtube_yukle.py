#!/usr/bin/env python3
"""
youtube_yukle.py - Videoyu resmi YouTube Data API v3 ile istediğin kanala yükler.

Modlar:
    --mod sor       (varsayılan) Başlık, açıklama, etiket, gizlilik gösterilir; onay/düzenleme istenir.
    --mod otomatik  Sormadan yükler (zamanlanmış/toplu işler için).

Birden fazla kanal:
    --kanal ana     → ilk seferde tarayıcıda o kanalın Google hesabını/marka hesabını seçersin.
    --kanal ikinci  → ayrı bir oturum anahtarı saklanır. Sonraki yüklemeler sormadan o kanala gider.

Kurulum (bir kez, ücretsiz):
    pip install google-api-python-client google-auth-oauthlib
    1) https://console.cloud.google.com → yeni proje → "YouTube Data API v3"ü etkinleştir
    2) OAuth izin ekranı (External, kendini test kullanıcısı ekle)
    3) Kimlik bilgileri → OAuth istemci kimliği → "Masaüstü uygulaması" → JSON indir
    4) Dosyayı ~/.ajan-merkezi/client_secret.json olarak kaydet

Not: Ücretsiz kota günde 10.000 birim; bir yükleme ~1.600 birim → günde yaklaşık 6 video.
Doğrulanmamış Google projelerinden yüklenen videolar YouTube tarafından "gizli" kilitlenebilir;
herkese açık yayın için projeyi Google'ın denetiminden geçirmen gerekebilir.

Örnek:
    python3 youtube_yukle.py video.mp4 --baslik "Evde Kahve" --aciklama "..." \
        --etiketler kahve,tarif --gizlilik private --kanal ana --mod sor
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

AYAR = Path.home() / ".ajan-merkezi"
KAPSAM = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]
GIZLILIK = ("private", "unlisted", "public")


def youtube_baglan(kanal: str):
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        sys.exit("Eksik paket: pip install google-api-python-client google-auth-oauthlib")

    gizli = AYAR / "client_secret.json"
    if not gizli.exists():
        sys.exit(f"{gizli} bulunamadı. Bu betiğin başındaki 'Kurulum' adımlarını izle.")
    jeton = AYAR / f"youtube_{kanal}.json"
    kimlik = None
    if jeton.exists():
        kimlik = Credentials.from_authorized_user_file(str(jeton), KAPSAM)
    if not kimlik or not kimlik.valid:
        if kimlik and kimlik.expired and kimlik.refresh_token:
            kimlik.refresh(Request())
        else:
            print(f"Tarayıcı açılıyor: '{kanal}' için yükleme yapılacak kanalın hesabını seç.")
            kimlik = InstalledAppFlow.from_client_secrets_file(str(gizli), KAPSAM).run_local_server(port=0)
        AYAR.mkdir(parents=True, exist_ok=True)
        jeton.write_text(kimlik.to_json())
        jeton.chmod(0o600)
    return build("youtube", "v3", credentials=kimlik)


def kanal_adi(yt) -> str:
    try:
        r = yt.channels().list(part="snippet", mine=True).execute()
        return r["items"][0]["snippet"]["title"]
    except Exception:
        return "(kanal adı okunamadı)"


def onay_iste(bilgi: dict, kanal: str) -> dict | None:
    while True:
        print("\n──────── YÜKLEME ÖNİZLEME ────────")
        print(f" Kanal     : {kanal}")
        print(f" Dosya     : {bilgi['dosya']}")
        print(f" Başlık    : {bilgi['baslik']}  ({len(bilgi['baslik'])}/100)")
        print(f" Açıklama  : {bilgi['aciklama'][:300]}{'…' if len(bilgi['aciklama']) > 300 else ''}")
        print(f" Etiketler : {', '.join(bilgi['etiketler'])}")
        print(f" Gizlilik  : {bilgi['gizlilik']}")
        if bilgi.get("kapak"):
            print(f" Kapak     : {bilgi['kapak']}")
        print("──────────────────────────────────")
        secim = input("[e] yükle  [b] başlığı değiştir  [a] açıklamayı değiştir  "
                      "[g] gizlilik  [h] iptal  > ").strip().lower()
        if secim in ("e", "evet", "y"):
            return bilgi
        if secim in ("h", "hayir", "hayır", "n", "iptal"):
            return None
        if secim == "b":
            bilgi["baslik"] = input("Yeni başlık: ").strip()[:100] or bilgi["baslik"]
        elif secim == "a":
            bilgi["aciklama"] = input("Yeni açıklama: ").strip() or bilgi["aciklama"]
        elif secim == "g":
            g = input("private / unlisted / public: ").strip()
            if g in GIZLILIK:
                bilgi["gizlilik"] = g


def yukle(dosya: str, baslik: str, aciklama: str = "", etiketler: list[str] | None = None,
          gizlilik: str = "private", kanal: str = "ana", mod: str = "sor",
          kapak: str | None = None, kategori: str = "22", kisa: bool = False) -> str | None:
    """Videoyu yükler, video kimliğini döndürür (iptalde None)."""
    from googleapiclient.http import MediaFileUpload

    if not Path(dosya).exists():
        sys.exit(f"Video bulunamadı: {dosya}")
    if kisa and "#shorts" not in (baslik + aciklama).lower():
        aciklama = (aciklama + "\n\n#Shorts").strip()
    bilgi = {"dosya": dosya, "baslik": baslik[:100], "aciklama": aciklama[:5000],
             "etiketler": etiketler or [], "gizlilik": gizlilik, "kapak": kapak}

    yt = youtube_baglan(kanal)
    ad = kanal_adi(yt)
    if mod == "sor":
        bilgi = onay_iste(bilgi, ad)
        if bilgi is None:
            print("İptal edildi, hiçbir şey yüklenmedi.")
            return None
    else:
        print(f"Otomatik mod: '{ad}' kanalına {bilgi['gizlilik']} olarak yükleniyor…")

    govde = {
        "snippet": {"title": bilgi["baslik"], "description": bilgi["aciklama"],
                    "tags": bilgi["etiketler"], "categoryId": kategori},
        "status": {"privacyStatus": bilgi["gizlilik"], "selfDeclaredMadeForKids": False},
    }
    medya = MediaFileUpload(dosya, chunksize=8 * 1024 * 1024, resumable=True)
    istek = yt.videos().insert(part="snippet,status", body=govde, media_body=medya)
    yanit = None
    while yanit is None:
        durum, yanit = istek.next_chunk()
        if durum:
            print(f"  yükleniyor… %{int(durum.progress() * 100)}")
    vid = yanit["id"]
    print(f"✅ Yüklendi: https://youtu.be/{vid}  ({bilgi['gizlilik']})")

    if bilgi.get("kapak") and Path(bilgi["kapak"]).exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(bilgi["kapak"])).execute()
            print("  kapak görseli ayarlandı")
        except Exception as h:
            print(f"  kapak ayarlanamadı (kanalın doğrulanmış olması gerekir): {h}")
    return vid


def main() -> int:
    p = argparse.ArgumentParser(description="YouTube'a video yükle (otomatik veya onaylı).")
    p.add_argument("video")
    p.add_argument("--baslik", required=False)
    p.add_argument("--aciklama", default="")
    p.add_argument("--etiketler", default="", help="virgülle ayrılmış")
    p.add_argument("--gizlilik", choices=GIZLILIK, default="private")
    p.add_argument("--kanal", default="ana", help="kayıtlı kanal adı (birden çok kanal için)")
    p.add_argument("--mod", choices=("sor", "otomatik"), default="sor")
    p.add_argument("--kapak", help="küçük resim dosyası (jpg/png)")
    p.add_argument("--shorts", action="store_true", help="#Shorts etiketi ekle")
    p.add_argument("--bilgi", help="başlık/açıklama/etiketleri içeren JSON dosyası (youtube_hat.py üretir)")
    a = p.parse_args()

    baslik, aciklama, etiketler = a.baslik, a.aciklama, [e.strip() for e in a.etiketler.split(",") if e.strip()]
    if a.bilgi:
        j = json.loads(Path(a.bilgi).read_text(encoding="utf-8"))
        baslik = baslik or j.get("baslik")
        aciklama = aciklama or j.get("aciklama", "")
        etiketler = etiketler or j.get("etiketler", [])
    if not baslik:
        baslik = Path(a.video).stem.replace("_", " ")
    vid = yukle(a.video, baslik, aciklama, etiketler, a.gizlilik, a.kanal, a.mod, a.kapak, kisa=a.shorts)
    return 0 if vid else 2


if __name__ == "__main__":
    sys.exit(main())
