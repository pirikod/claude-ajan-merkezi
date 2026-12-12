# 🤖 Claude Ajan Merkezi

Claude masaüstü uygulamasında **yan panel**. İçinde dört kategori var. Bir araca bastığında
Claude onu kurar, ücretsiz API'lerle ayarlar ve ilk kullanımı seninle birlikte yapar.

| Kategori | İçinde neler var |
| --- | --- |
| 🎬 **YouTube Otomatik Video** | Konu → başlık → senaryo → seslendirme → kurgu → video → kanalına yükleme |
| 📱 **Sosyal Medya İçerik Üretimi** | Tek konudan X, Instagram, LinkedIn, TikTok, Facebook gönderisi; planlama ve paylaşım |
| 🛠️ **Uygulama (App) Geliştirme** | Ne istediğini yazarsın, ajanlar uygulamayı yazar |
| 🔑 **Ücretsiz API Geçiş Merkezi** | Bir ücretsiz API'nin limiti dolunca otomatik olarak sıradakine geçer |

Panelin üstündeki **Yükleme** seçeneği:
- **✋ Onay sor**: yüklemeden ya da paylaşmadan önce başlığı, açıklamayı ve gizliliği gösterir, onayını bekler.
- **⚡ Otomatik**: sormadan yükler (toplu ya da zamanlanmış işler için).

## Kurulum (masaüstü uygulaması)

Claude Code'da (masaüstü uygulaması ya da terminal) sırayla yaz:

```
/plugin marketplace add pirikod/claude-ajan-merkezi
```

```
/plugin install ajan-merkezi@claude-ajan-merkezi
```

Ardından yeni bir oturum aç ya da `/ajan-merkezi` yaz; panel sağda açılır.
Betiklerin çalışması için bu repoyu bilgisayarına da indirip o klasörde oturum açmalısın:

```bash
git clone https://github.com/pirikod/claude-ajan-merkezi.git
```

## Ücretsiz API'ler: geçiş mantığı

`.env.ornek` dosyasını `.env` adıyla kopyala ve aldığın ücretsiz anahtarları yaz (en az biri yeterli).
Sıra: **Gemini → Groq → OpenRouter (:free) → Cerebras → Mistral → Pollinations (anahtarsız) → Ollama (yerel)**.
Bir sağlayıcı limit (429), hata ya da zaman aşımı verirse sıradakine otomatik geçilir.

Kontrol et ve eksik satırları otomatik tamamla (değerler ekrana yazılmaz, MoneyPrinterTurbo'nun `config.toml` dosyası da ayarlanır):

```bash
python3 betikler/env_kontrol.py
```

```bash
python3 betikler/ucretsiz_api.py --test
```

Başka araçları (MoneyPrinterTurbo, gpt-pilot, OpenHands…) da aynı mantığa bağlamak için
`betikler/litellm_ucretsiz.yaml` ile LiteLLM'i başlat ve onlara `http://localhost:4000` adresini ver.

Diğer ücretsiz servisler: seslendirme için **edge-tts** (Türkçe sesler var), stok video için **Pixabay** (ya da Coverr/Pexels),
altyazı için **faster-whisper** (yerel), görsel için **Pollinations**, yükleme için **YouTube Data API**
(günde yaklaşık 6 video).

## Bu reponun kendi betikleri (`betikler/`)

| Betik | Ne yapar |
| --- | --- |
| `youtube_hat.py` | Tam hat: senarist ajanı ve paketleme ajanı (ücretsiz API) → MoneyPrinterTurbo ile video → Pollinations ile kapak → YouTube'a yükleme |
| `youtube_yukle.py` | Resmi API ile istediğin kanala yükler; `--kanal` ile birden çok kanal, `--mod sor/otomatik` |
| `sosyal_icerik.py` | Strateji, yazar ve görsel ajanları → platforma uygun gönderiler (JSON/CSV, Postiz ya da n8n'e verilebilir) |
| `ucretsiz_api.py` | Ücretsiz LLM sağlayıcıları arasında otomatik geçiş + ücretsiz görsel |
| `env_kontrol.py` | `.env`'i kontrol eder, eksik/yanlış yazılmış satırları düzeltir, MoneyPrinterTurbo ayarını eşler |
| `kur.py` | `liste`, `kur <id>`, `bilgi <id>`, `guncelle <id>`: GitHub araçlarını indirir ve kurar |
| `katalog_senkron.py` | `katalog.json` değişince paneli günceller |

## Kataloğa alınan GitHub projeleri

Yıldız sayıları 2026-12-12 tarihinde GitHub API ile kontrol edildi.

- **YouTube:** harry0703/MoneyPrinterTurbo ★148k, FujiwaraChoki/MoneyPrinterV2 ★32k, elebumm/RedditVideoMakerBot ★12k,
  linyqh/NarratoAI ★12k, Anil-matcha/AI-Youtube-Shorts-Generator ★6.7k, WyattBlue/auto-editor ★6.4k
- **Sosyal medya:** n8n-io/n8n ★213k, Zie619/n8n-workflows ★57k, gitroomhq/postiz-app ★43k,
  inovector/mixpost ★4k, langchain-ai/social-media-agent ★3k
- **Uygulama:** OpenHands/OpenHands ★95k, Pythagora-io/gpt-pilot ★33k, dyad-sh/dyad ★22k
- **Ücretsiz API:** BerriAI/litellm ★65k, SYSTRAN/faster-whisper ★27k, mnfst/awesome-free-llm-apis ★15k,
  rany2/edge-tts ★12k, pollinations/pollinations ★5k

Yeni araç eklemek için `katalog.json`'a ekle, sonra `python3 betikler/katalog_senkron.py` çalıştır.

## Bilmen gerekenler

- AGPL/GPL lisanslı araçlar (MoneyPrinterV2, Postiz, RedditVideoMaker) kişisel kullanımda serbesttir. Değiştirip başkalarına hizmet olarak sunarsan kaynak kodunu paylaşman gerekir.
- Doğrulanmamış bir Google Cloud projesinden yüklenen videoları YouTube "gizli" olarak kilitleyebilir. Herkese açık otomatik yükleme için projenin Google denetiminden geçmesi gerekebilir. Bu yüzden varsayılan gizlilik `private`.
- Ücretsiz katmanların model adları ve limitleri zamanla değişir. `--test` hangi sağlayıcının çalıştığını gösterir; gerekirse `.env` içinde `<SAGLAYICI>_MODEL` ile model adını değiştir.
- YouTube skill'leri (`/yt-script`, `/yt-package` …) `.claude/skills/` klasöründe kurulu.
