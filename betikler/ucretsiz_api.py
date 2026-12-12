#!/usr/bin/env python3
"""
ucretsiz_api.py - Ücretsiz yapay zekâ API'leri arasında otomatik geçiş.

Bir sağlayıcı limit (429), hata (5xx), zaman aşımı veya eksik anahtar verirse
sıradakine geçer. Yalnızca Python standart kütüphanesi kullanılır.

Kullanım:
    python3 ucretsiz_api.py "Bana 3 YouTube başlığı öner: evde kahve"
    python3 ucretsiz_api.py --test          # hangi API'ler çalışıyor?
    python3 ucretsiz_api.py --gorsel "kahve fincanı, sinematik" -o kapak.jpg

Başka betikten:
    from ucretsiz_api import sor, gorsel_uret
    metin = sor("...", sistem="Sen bir YouTube senaristisin.")

Anahtarlar .env dosyasından veya ortam değişkenlerinden okunur (.env.ornek'e bak).
Model adları değişirse .env içinde <SAGLAYICI>_MODEL ile değiştirebilirsin.
Sırayı değiştirmek için: API_SIRASI=groq,gemini,pollinations
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent


def env_yukle() -> None:
    """Repo kökündeki .env dosyasını (varsa) ortam değişkenlerine yükler."""
    dosya = KOK / ".env"
    if not dosya.exists():
        return
    for satir in dosya.read_text(encoding="utf-8").splitlines():
        satir = satir.strip()
        if not satir or satir.startswith("#") or "=" not in satir:
            continue
        ad, deger = satir.split("=", 1)
        deger = deger.strip()
        if deger[:1] in ('"', "'") and deger[1:].find(deger[0]) >= 0:
            deger = deger[1:1 + deger[1:].find(deger[0])]  # tırnaklı değer
        else:
            deger = ("" if deger.startswith("#") else deger.split(" #", 1)[0]).strip()
        if deger:  # boş anahtarlar yok sayılır
            os.environ.setdefault(ad.strip(), deger)


env_yukle()

# Hepsi OpenAI uyumlu /chat/completions ucu sunar.
SAGLAYICILAR = {
    "gemini": {
        # Yerel (native) uç: hem eski "AIza" hem yeni "AQ." anahtarlarını kabul eder.
        # OpenAI uyumlu uç yeni "AQ." anahtarlarını reddettiği için kullanılmaz.
        "url": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "anahtar": "GEMINI_API_KEY",
        "model": "gemini-2.5-flash",
        "kayit": "https://aistudio.google.com/apikey",
    },
    "groq": {
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "anahtar": "GROQ_API_KEY",
        "model": "llama-3.3-70b-versatile",
        "kayit": "https://console.groq.com/keys",
    },
    "openrouter": {
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "anahtar": "OPENROUTER_API_KEY",
        "model": "meta-llama/llama-3.3-70b-instruct:free",
        "kayit": "https://openrouter.ai/keys",
    },
    "cerebras": {
        "url": "https://api.cerebras.ai/v1/chat/completions",
        "anahtar": "CEREBRAS_API_KEY",
        "model": "llama3.1-8b",
        "kayit": "https://cloud.cerebras.ai",
    },
    "mistral": {
        "url": "https://api.mistral.ai/v1/chat/completions",
        "anahtar": "MISTRAL_API_KEY",
        "model": "mistral-small-latest",
        "kayit": "https://console.mistral.ai/api-keys",
    },
    "pollinations": {
        "url": "https://text.pollinations.ai/openai",
        "anahtar": "POLLINATIONS_API_KEY",  # isteğe bağlı
        "anahtarsiz": True,
        "model": "openai",
        "kayit": "https://auth.pollinations.ai",
    },
    "ollama": {
        "url": os.environ.get("OLLAMA_URL", "http://localhost:11434") + "/v1/chat/completions",
        "anahtar": "",
        "anahtarsiz": True,
        "yerel": True,
        "model": "llama3.2",
        "kayit": "https://ollama.com/download",
    },
}

VARSAYILAN_SIRA = ["gemini", "groq", "openrouter", "cerebras", "mistral", "pollinations", "ollama"]


class TumuBasarisiz(RuntimeError):
    pass


def sira() -> list[str]:
    ozel = os.environ.get("API_SIRASI", "").strip()
    if ozel:
        return [s.strip() for s in ozel.split(",") if s.strip() in SAGLAYICILAR]
    return VARSAYILAN_SIRA


def _model(ad: str) -> str:
    return os.environ.get(f"{ad.upper()}_MODEL") or SAGLAYICILAR[ad]["model"]


def _kullanilabilir(ad: str) -> tuple[bool, str]:
    s = SAGLAYICILAR[ad]
    if s.get("anahtarsiz") or os.environ.get(s["anahtar"]):
        return True, ""
    return False, f"{s['anahtar']} yok ({s['kayit']} adresinden ücretsiz alınır)"


def _gemini_istek(mesajlar: list[dict], zaman_asimi: float, sicaklik: float) -> str:
    sistem = "\n".join(m["content"] for m in mesajlar if m["role"] == "system")
    govde: dict = {
        "contents": [{"role": "user" if m["role"] == "user" else "model", "parts": [{"text": m["content"]}]}
                     for m in mesajlar if m["role"] != "system"],
        "generationConfig": {"temperature": sicaklik},
    }
    if sistem:
        govde["systemInstruction"] = {"parts": [{"text": sistem}]}
    url = SAGLAYICILAR["gemini"]["url"].format(model=_model("gemini"))
    req = urllib.request.Request(url, data=json.dumps(govde).encode(), method="POST", headers={
        "Content-Type": "application/json", "User-Agent": "ajan-merkezi/1.0",
        "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "")})
    with urllib.request.urlopen(req, timeout=zaman_asimi) as yanit:
        veri = json.loads(yanit.read().decode("utf-8"))
    parcalar = veri["candidates"][0]["content"]["parts"]
    metin = "".join(p.get("text", "") for p in parcalar if not p.get("thought"))
    if not metin.strip():
        raise ValueError("boş yanıt")
    return metin.strip()


def _istek(ad: str, mesajlar: list[dict], zaman_asimi: float, sicaklik: float) -> str:
    if ad == "gemini":
        return _gemini_istek(mesajlar, zaman_asimi, sicaklik)
    s = SAGLAYICILAR[ad]
    govde = json.dumps({"model": _model(ad), "messages": mesajlar, "temperature": sicaklik}).encode()
    basliklar = {"Content-Type": "application/json", "User-Agent": "ajan-merkezi/1.0"}
    anahtar = os.environ.get(s["anahtar"], "") if s["anahtar"] else ""
    if anahtar:
        basliklar["Authorization"] = f"Bearer {anahtar}"
    if ad == "openrouter":
        basliklar["X-Title"] = "ajan-merkezi"
    req = urllib.request.Request(s["url"], data=govde, headers=basliklar, method="POST")
    with urllib.request.urlopen(req, timeout=zaman_asimi) as yanit:
        veri = json.loads(yanit.read().decode("utf-8"))
    metin = veri["choices"][0]["message"]["content"]
    if not metin or not metin.strip():
        raise ValueError("boş yanıt")
    return metin.strip()


def sor(istem: str, sistem: str = "", zaman_asimi: float = 60, sicaklik: float = 0.8,
        ayrintili: bool = False) -> str:
    """İstemi sırayla sağlayıcılara gönderir; ilk başarılı yanıtı döndürür."""
    mesajlar = ([{"role": "system", "content": sistem}] if sistem else []) + [
        {"role": "user", "content": istem}
    ]
    hatalar = []
    for ad in sira():
        uygun, neden = _kullanilabilir(ad)
        if not uygun:
            hatalar.append(f"{ad}: {neden}")
            continue
        for deneme in range(2):  # geçici hatada bir kez daha dene
            try:
                metin = _istek(ad, mesajlar, zaman_asimi, sicaklik)
                if ayrintili:
                    print(f"[ucretsiz_api] yanıt veren: {ad} ({_model(ad)})", file=sys.stderr)
                return metin
            except urllib.error.HTTPError as h:
                kod = h.code
                hatalar.append(f"{ad}: HTTP {kod}")
                if kod in (500, 502, 503) and deneme == 0:
                    time.sleep(2)
                    continue
                break  # 401/403/404/429 → sıradaki sağlayıcı
            except Exception as h:  # zaman aşımı, bağlantı, bozuk yanıt
                hatalar.append(f"{ad}: {type(h).__name__}: {str(h)[:80]}")
                break
    raise TumuBasarisiz("Hiçbir ücretsiz API yanıt vermedi:\n  " + "\n  ".join(hatalar))


def json_sor(istem: str, sistem: str = "", **kw) -> dict | list:
    """Yanıtı JSON olarak ister ve ayrıştırır (```json bloklarını temizler)."""
    metin = sor(istem + "\n\nYalnızca geçerli JSON döndür, başka hiçbir şey yazma.", sistem, **kw)
    metin = metin.strip()
    if metin.startswith("```"):
        metin = metin.split("\n", 1)[1].rsplit("```", 1)[0]
    bas = min([i for i in (metin.find("{"), metin.find("[")) if i >= 0], default=0)
    return json.loads(metin[bas:])


def gorsel_uret(istem: str, cikti: str, genislik: int = 1280, yukseklik: int = 720) -> str:
    """Pollinations ile ücretsiz görsel üretir ve dosyaya kaydeder."""
    url = (
        "https://image.pollinations.ai/prompt/" + urllib.parse.quote(istem)
        + f"?width={genislik}&height={yukseklik}&nologo=true&seed={int(time.time()) % 100000}"
    )
    basliklar = {"User-Agent": "ajan-merkezi/1.0"}
    if os.environ.get("POLLINATIONS_API_KEY"):
        basliklar["Authorization"] = f"Bearer {os.environ['POLLINATIONS_API_KEY']}"
    req = urllib.request.Request(url, headers=basliklar)
    with urllib.request.urlopen(req, timeout=180) as yanit:
        Path(cikti).write_bytes(yanit.read())
    return cikti


def test() -> int:
    print("Ücretsiz API durumu (sıra: " + " → ".join(sira()) + ")\n")
    calisan = 0
    for ad in sira():
        uygun, neden = _kullanilabilir(ad)
        if not uygun:
            print(f"  ⚪ {ad:<13} atlandı  – {neden}")
            continue
        try:
            t = time.time()
            yanit = _istek(ad, [{"role": "user", "content": "Sadece 'tamam' yaz."}], 30, 0)
            print(f"  🟢 {ad:<13} çalışıyor ({time.time() - t:.1f} sn, model {_model(ad)}): {yanit[:30]!r}")
            calisan += 1
        except urllib.error.HTTPError as h:
            not_ = {401: "anahtar geçersiz", 403: "erişim yok", 404: "model adı değişmiş olabilir → "
                    f"{ad.upper()}_MODEL ayarla", 429: "limit doldu, sonra tekrar dene"}.get(h.code, "")
            print(f"  🔴 {ad:<13} HTTP {h.code} {not_}")
        except Exception as h:
            ipucu = " (Ollama kurulu ve açık mı?)" if SAGLAYICILAR[ad].get("yerel") else ""
            print(f"  🔴 {ad:<13} {type(h).__name__}: {str(h)[:60]}{ipucu}")
    print(f"\n{calisan} sağlayıcı çalışıyor." + ("" if calisan else " En az bir ücretsiz anahtar ekle (.env)."))
    return 0 if calisan else 1


def main() -> int:
    import argparse

    p = argparse.ArgumentParser(description="Ücretsiz API'ler arasında otomatik geçişle yapay zekâya sor.")
    p.add_argument("istem", nargs="?", help="Sorulacak metin")
    p.add_argument("--sistem", default="", help="Sistem talimatı")
    p.add_argument("--test", action="store_true", help="Tüm sağlayıcıları test et")
    p.add_argument("--gorsel", metavar="ISTEM", help="Pollinations ile görsel üret")
    p.add_argument("-o", "--cikti", default="gorsel.jpg", help="Görsel dosya adı")
    a = p.parse_args()
    if a.test:
        return test()
    if a.gorsel:
        print(gorsel_uret(a.gorsel, a.cikti))
        return 0
    if not a.istem:
        p.print_help()
        return 1
    try:
        print(sor(a.istem, a.sistem, ayrintili=True))
    except TumuBasarisiz as h:
        print(h, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
