#!/usr/bin/env python3
"""
kur.py - katalog.json'daki araçları listeler ve kurar.

    python3 kur.py liste                     # tüm kategoriler ve araçlar
    python3 kur.py kur moneyprinterturbo     # GitHub'dan indir + sanal ortam + bağımlılıklar
    python3 kur.py kur postiz n8n            # birden çok
    python3 kur.py bilgi dyad                # açıklama ve kurulum sonrası adımlar
    python3 kur.py guncelle moneyprinterturbo

Araçlar ~/ajan-merkezi/araclar/<id> klasörüne kurulur (AJAN_KLASOR ile değiştirilebilir).
Windows, macOS ve Linux'ta çalışır. Gerekli: git, Python 3.10+; docker türündekiler için Docker.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
HEDEF = Path(os.environ.get("AJAN_KLASOR", Path.home() / "ajan-merkezi" / "araclar"))
WIN = os.name == "nt"


def katalog() -> list[dict]:
    return json.loads((KOK / "katalog.json").read_text(encoding="utf-8"))["kategoriler"]


def bul(arac_id: str) -> dict:
    for k in katalog():
        for a in k["araclar"]:
            if a["id"] == arac_id:
                return a
    sys.exit(f"'{arac_id}' bulunamadı. 'python3 kur.py liste' ile bak.")


def calistir(komut: list[str], cwd: Path | None = None) -> None:
    print("  $ " + " ".join(komut))
    subprocess.run(komut, cwd=cwd, check=True)


def liste() -> None:
    for k in katalog():
        print(f"\n{k['baslik']}\n  {k['aciklama']}")
        for a in k["araclar"]:
            yildiz = f"★{a['yildiz']:,}".replace(",", ".") if a["yildiz"] else "bu repo"
            print(f"   • {a['id']:<20} {a['ad']}  ({yildiz})")


def bilgi(arac_id: str) -> None:
    a = bul(arac_id)
    print(f"{a['ad']}\n{a['ozet']}")
    if a.get("repo"):
        print(f"GitHub : https://github.com/{a['repo']}  ★{a['yildiz']}  lisans {a['lisans']}")
    if a.get("komut"):
        print(f"Komut  : {a['komut']}")
    if a.get("kurulum_sonrasi"):
        print(f"Sonra  : {a['kurulum_sonrasi']}")


def pip_yolu(venv: Path) -> str:
    return str(venv / ("Scripts" if WIN else "bin") / ("pip.exe" if WIN else "pip"))


def kur(arac_id: str, guncelle: bool = False) -> None:
    a = bul(arac_id)
    tur = a["tur"]
    print(f"\n▶ {a['ad']}")
    if tur in ("betik", "skill", "istem"):
        print(f"  Kurulum gerekmez. Kullanım: {a.get('komut', '')}")
        return
    if tur == "pip":
        calistir([sys.executable, "-m", "pip", "install", "--user", "-U", a["pip"]])
        print(f"  Sonra: {a.get('kurulum_sonrasi', '')}")
        return
    if not shutil.which("git"):
        sys.exit("git bulunamadı. https://git-scm.com adresinden kur.")
    klasor = HEDEF / arac_id
    url = f"https://github.com/{a['repo']}.git"
    if klasor.exists():
        if guncelle:
            calistir(["git", "pull", "--ff-only"], klasor)
        else:
            print(f"  Zaten var: {klasor}  (güncellemek için: kur.py guncelle {arac_id})")
    else:
        HEDEF.mkdir(parents=True, exist_ok=True)
        calistir(["git", "clone", "--depth", "1", url, str(klasor)])

    if tur == "python" and (klasor / "requirements.txt").exists():
        venv = klasor / ".venv"
        if not venv.exists():
            calistir([sys.executable, "-m", "venv", str(venv)])
        calistir([pip_yolu(venv), "install", "-r", "requirements.txt"], klasor)
        etkin = (f"{venv}\\Scripts\\activate" if WIN else f"source {venv}/bin/activate")
        print(f"  Sanal ortamı etkinleştir: {etkin}")
    elif tur == "node":
        if shutil.which("yarn"):
            calistir(["yarn", "install"], klasor)
        elif shutil.which("npm"):
            calistir(["npm", "install"], klasor)
        else:
            print("  Node.js bulunamadı: https://nodejs.org")
    elif tur == "docker" and not shutil.which("docker"):
        print("  Docker bulunamadı: https://www.docker.com/products/docker-desktop")

    print(f"  📁 {klasor}")
    if a.get("kurulum_sonrasi"):
        print(f"  Sonraki adım: {a['kurulum_sonrasi']}")
    print("  Ücretsiz API anahtarlarını aynı mantıkla girmek için repo kökündeki .env dosyasına bak.")


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "yardim"):
        print(__doc__)
        return 0
    komut, argumanlar = sys.argv[1], sys.argv[2:]
    if komut == "liste":
        liste()
    elif komut == "bilgi":
        for x in argumanlar:
            bilgi(x)
    elif komut in ("kur", "guncelle"):
        if not argumanlar:
            sys.exit("Hangi araç? Örnek: kur.py kur moneyprinterturbo")
        for x in argumanlar:
            try:
                kur(x, guncelle=komut == "guncelle")
            except subprocess.CalledProcessError as h:
                print(f"  ✖ {x} kurulamadı: {h}")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
