#!/usr/bin/env python3
"""katalog.json → plugins/ajan-merkezi/hooks/katalog.ts (yan panelin okuduğu kopya).
katalog.json'u değiştirdikten sonra çalıştır:  python3 betikler/katalog_senkron.py"""
import json
from pathlib import Path

kok = Path(__file__).resolve().parent.parent
veri = json.loads((kok / "katalog.json").read_text(encoding="utf-8"))["kategoriler"]
hedef = kok / "plugins/ajan-merkezi/hooks/katalog.ts"
hedef.write_text(
    "// Otomatik üretildi: betikler/katalog_senkron.py. Elle düzenleme, katalog.json'u düzenle.\n"
    "import type { Kategori } from '../types'\n\n"
    f"export const KATALOG: readonly Kategori[] = {json.dumps(veri, ensure_ascii=False, indent=2)}\n",
    encoding="utf-8",
)
print(f"yazıldı: {hedef.relative_to(kok)} ({sum(len(k['araclar']) for k in veri)} araç)")
