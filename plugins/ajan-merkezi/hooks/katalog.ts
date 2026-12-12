// Otomatik üretildi: betikler/katalog_senkron.py. Elle düzenleme, katalog.json'u düzenle.
import type { Kategori } from '../types'

export const KATALOG: readonly Kategori[] = [
  {
    "id": "youtube",
    "baslik": "🎬 YouTube Otomatik Video",
    "aciklama": "Konu ver → başlık, senaryo, seslendirme, kurgu, video → kanalına yükle (otomatik ya da onay sorarak).",
    "araclar": [
      {
        "id": "tam-hat",
        "ad": "Tam Otomatik Hat: Konu → Video → YouTube",
        "ozet": "Bu reponun kendi betiği. MoneyPrinterTurbo ile videoyu üretir, ücretsiz API ile başlık/açıklama/etiket yazar, sonra yükleme modunu (otomatik/sor) uygular.",
        "repo": "",
        "yildiz": 0,
        "lisans": "MIT",
        "tur": "betik",
        "komut": "python3 betikler/youtube_hat.py --konu \"KONU\" --mod sor"
      },
      {
        "id": "moneyprinterturbo",
        "ad": "Konudan Kısa Video Üretici",
        "ozet": "Konu/anahtar kelimeden senaryo, ücretsiz seslendirme (edge-tts), ücretsiz stok görüntü (Pixabay, Coverr veya Pexels), altyazı ve müzikle HD kısa video. Web arayüzü + API. Gemini, Groq, OpenRouter, Ollama destekler.",
        "repo": "harry0703/MoneyPrinterTurbo",
        "yildiz": 148883,
        "lisans": "MIT",
        "tur": "python",
        "kurulum_sonrasi": "config.example.toml dosyasını config.toml olarak kopyala, video_source = \"pixabay\" yap ve pixabay_api_keys alanına ücretsiz Pixabay anahtarını yaz (https://pixabay.com/api/docs/). Web arayüzü: sh webui.sh  |  API: python main.py (port 8080)"
      },
      {
        "id": "moneyprinterv2",
        "ad": "Shorts Üret + YouTube'a Otomatik Yükle",
        "ozet": "YouTube Shorts üretip zamanlanmış olarak kanala yükler (Firefox profili ile). Ayrıca X/Twitter botu ve affiliate modülleri içerir. Yerel Ollama ile ücretsiz çalışır.",
        "repo": "FujiwaraChoki/MoneyPrinterV2",
        "yildiz": 32705,
        "lisans": "AGPL-3.0",
        "tur": "python",
        "kurulum_sonrasi": "config.example.json → config.json, ardından python src/main.py"
      },
      {
        "id": "narratoai",
        "ad": "Yapay Zekâ Anlatım ve Kurgu",
        "ozet": "Mevcut bir videoyu yapay zekâ ile izler, anlatım metni yazar, seslendirir ve otomatik keser/kurgular.",
        "repo": "linyqh/NarratoAI",
        "yildiz": 12083,
        "lisans": "MIT",
        "tur": "python",
        "kurulum_sonrasi": "config.example.toml → config.toml, streamlit run webui.py"
      },
      {
        "id": "redditvideomaker",
        "ad": "Reddit Hikâyesinden Video",
        "ozet": "Reddit gönderi ve yorumlarını seslendirip arka plan videosu ile tek komutta video yapar.",
        "repo": "elebumm/RedditVideoMakerBot",
        "yildiz": 12574,
        "lisans": "GPL-3.0",
        "tur": "python",
        "kurulum_sonrasi": "python main.py (ilk çalıştırmada ayarları sorar)"
      },
      {
        "id": "shorts-kesici",
        "ad": "Uzun Videodan Shorts Kesici",
        "ozet": "Uzun videodaki en ilgi çekici anları bulur, dikey Shorts olarak keser, yüzü ortalar.",
        "repo": "Anil-matcha/AI-Youtube-Shorts-Generator",
        "yildiz": 6779,
        "lisans": "MIT",
        "tur": "python",
        "kurulum_sonrasi": "README'deki .env ayarlarını yap, python main.py"
      },
      {
        "id": "auto-editor",
        "ad": "Sessiz Yerleri Otomatik Kes",
        "ozet": "Kayıttaki sessiz/ölü kısımları otomatik keser. Premiere, DaVinci, Final Cut için kurgu dosyası da çıkarır.",
        "repo": "WyattBlue/auto-editor",
        "yildiz": 6403,
        "lisans": "Unlicense",
        "tur": "pip",
        "pip": "auto-editor",
        "kurulum_sonrasi": "auto-editor video.mp4"
      },
      {
        "id": "youtube-yukle",
        "ad": "YouTube Yükleyici (Otomatik / Sor)",
        "ozet": "Bu reponun kendi betiği. Resmi YouTube Data API ile yükler. 'sor' modunda başlık, açıklama, gizlilik ayarını gösterip onay ister.",
        "repo": "",
        "yildiz": 0,
        "lisans": "MIT",
        "tur": "betik",
        "komut": "python3 betikler/youtube_yukle.py video.mp4 --baslik \"...\" --mod sor"
      },
      {
        "id": "yt-yardimcilar",
        "ad": "Senaryo, Başlık, SEO Yardımcıları (kurulu)",
        "ozet": "Daha önce kurulan 11 yt-* skill'i: /yt-script, /yt-package, /yt-seo, /yt-edit, /yt-shorts, /yt-chapters, /yt-retention, /yt-viral, /yt-plan, /yt-comment, /yt-audit.",
        "repo": "Jakeschincariol/youtube-agent-skill",
        "yildiz": 0,
        "lisans": "MIT",
        "tur": "skill",
        "komut": "/yt-script"
      }
    ]
  },
  {
    "id": "sosyal",
    "baslik": "📱 Sosyal Medya İçerik Üretimi",
    "aciklama": "Tek konudan X, Instagram, LinkedIn, TikTok, Facebook gönderileri; planlama ve onaylı paylaşım.",
    "araclar": [
      {
        "id": "sosyal-icerik",
        "ad": "Tek Konudan Tüm Platformlara Gönderi",
        "ozet": "Bu reponun kendi betiği. Ücretsiz API ile her platforma uygun metin + hashtag yazar, Pollinations ile ücretsiz görsel üretir. Paylaşmadan önce sana gösterir.",
        "repo": "",
        "yildiz": 0,
        "lisans": "MIT",
        "tur": "betik",
        "komut": "python3 betikler/sosyal_icerik.py --konu \"KONU\" --platform x,instagram,linkedin"
      },
      {
        "id": "postiz",
        "ad": "Çoklu Platform Planlayıcı ve Paylaşım Merkezi",
        "ozet": "Kendi sunucunda çalışan ücretsiz Buffer/Hootsuite alternatifi. 20+ platform (X, Instagram, TikTok, YouTube, LinkedIn, Facebook…), takvim, yapay zekâ ile içerik, ekip onayı.",
        "repo": "gitroomhq/postiz-app",
        "yildiz": 43608,
        "lisans": "AGPL-3.0",
        "tur": "docker",
        "kurulum_sonrasi": "Docker ile: docker compose up -d (README'deki docker-compose.yml). Arayüz: http://localhost:5000"
      },
      {
        "id": "social-media-agent",
        "ad": "Sosyal Medya Ajanı (araştır → yaz → onayla)",
        "ozet": "Bir bağlantıyı okur, özetler, X ve LinkedIn gönderisi yazar ve paylaşmadan önce insan onayı ister.",
        "repo": "langchain-ai/social-media-agent",
        "yildiz": 3091,
        "lisans": "MIT",
        "tur": "node",
        "kurulum_sonrasi": ".env.example → .env, yarn install, yarn langgraph:in_mem:up"
      },
      {
        "id": "n8n",
        "ad": "Görsel İş Akışı Otomasyonu",
        "ozet": "Sürükle-bırak otomasyon: RSS → yapay zekâ → sosyal medya gibi akışlar. Kendi bilgisayarında ücretsiz.",
        "repo": "n8n-io/n8n",
        "yildiz": 213910,
        "lisans": "Sustainable-Use",
        "tur": "docker",
        "kurulum_sonrasi": "docker run -it --rm -p 5678:5678 -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n  →  http://localhost:5678"
      },
      {
        "id": "n8n-workflows",
        "ad": "Hazır n8n Akış Şablonları (binlerce)",
        "ozet": "n8n için hazır akış koleksiyonu: sosyal medya paylaşımı, YouTube, içerik üretimi şablonları. n8n'e içe aktarılır.",
        "repo": "Zie619/n8n-workflows",
        "yildiz": 57451,
        "lisans": "MIT",
        "tur": "veri",
        "kurulum_sonrasi": "workflows/ klasöründen istediğin .json dosyasını n8n → Import from file ile yükle"
      },
      {
        "id": "mixpost",
        "ad": "Basit Sosyal Medya Planlayıcı",
        "ozet": "Kendi sunucunda gönderi planlama ve yönetim. Postiz'e göre daha sade.",
        "repo": "inovector/mixpost",
        "yildiz": 4008,
        "lisans": "MIT",
        "tur": "docker",
        "kurulum_sonrasi": "README'deki Docker kurulumunu izle"
      }
    ]
  },
  {
    "id": "uygulama",
    "baslik": "🛠️ Uygulama (App) Geliştirme",
    "aciklama": "Ne istediğini yaz, yapay zekâ ajanları uygulamayı kursun. Ücretsiz API anahtarlarıyla çalışır.",
    "araclar": [
      {
        "id": "dyad",
        "ad": "Yazarak Uygulama Yap (yerel, Lovable benzeri)",
        "ozet": "Bilgisayarında çalışan ücretsiz uygulama oluşturucu. Gemini, OpenRouter ücretsiz modelleri veya Ollama ile çalışır. Web uygulamasını anında önizler.",
        "repo": "dyad-sh/dyad",
        "yildiz": 22585,
        "lisans": "Apache-2.0 (çekirdek)",
        "tur": "indir",
        "kurulum_sonrasi": "Hazır kurulum dosyası: https://www.dyad.sh  (Windows/Mac). Ayarlar → AI Providers → ücretsiz Gemini anahtarını gir"
      },
      {
        "id": "openhands",
        "ad": "Yapay Zekâ Yazılımcı Ajanı",
        "ozet": "Kod yazan, test eden, komut çalıştıran otonom geliştirici ajan. LiteLLM sayesinde her modelle (ücretsiz olanlar dahil) çalışır.",
        "repo": "OpenHands/OpenHands",
        "yildiz": 95404,
        "lisans": "MIT",
        "tur": "docker",
        "kurulum_sonrasi": "README'deki 'uv tool install openhands' veya Docker komutunu çalıştır, http://localhost:3000"
      },
      {
        "id": "gpt-pilot",
        "ad": "Adım Adım Uygulama Kuran Ajan",
        "ozet": "Sana soru sorarak uygulamanın tamamını adım adım yazan ajan ekibi (mimar, geliştirici, testçi).",
        "repo": "Pythagora-io/gpt-pilot",
        "yildiz": 33622,
        "lisans": "FSL-1.1",
        "tur": "python",
        "kurulum_sonrasi": "config.json içinde llm ayarını OpenRouter/Groq gibi OpenAI uyumlu ücretsiz uca yönlendir, python main.py"
      },
      {
        "id": "claude-uygulama",
        "ad": "Claude ile Uygulama Başlat",
        "ozet": "Hiçbir şey kurmadan: ne istediğini söyle, Claude bu repoda yeni bir uygulama klasörü açıp kodlasın.",
        "repo": "",
        "yildiz": 0,
        "lisans": "-",
        "tur": "istem",
        "komut": "Bana yeni bir uygulama yapmak istiyorum. Önce ne tür bir uygulama istediğimi ve hangi platformda (web, mobil, masaüstü) çalışacağını sor."
      }
    ]
  },
  {
    "id": "api",
    "baslik": "🔑 Ücretsiz API Geçiş Merkezi",
    "aciklama": "Bir ücretsiz API'nin limiti dolunca otomatik olarak sıradakine geçer. Tüm araçlar bu mantıkla ayarlanır.",
    "araclar": [
      {
        "id": "api-test",
        "ad": "Ücretsiz API'leri Test Et",
        "ozet": "Bu reponun kendi betiği. .env dosyandaki anahtarları dener; hangisi çalışıyor, hangisi limitte gösterir. Sıra: Gemini → Groq → OpenRouter → Cerebras → Mistral → Pollinations (anahtarsız) → Ollama (yerel).",
        "repo": "",
        "yildiz": 0,
        "lisans": "MIT",
        "tur": "betik",
        "komut": "python3 betikler/ucretsiz_api.py --test"
      },
      {
        "id": "litellm",
        "ad": "LiteLLM – Tüm Modeller Tek Adreste",
        "ozet": "100+ sağlayıcıyı tek OpenAI uyumlu adrese toplar, limit/hata olunca yedek modele geçer (fallbacks). Diğer araçları buna yönlendirebilirsin.",
        "repo": "BerriAI/litellm",
        "yildiz": 64984,
        "lisans": "MIT (çekirdek)",
        "tur": "pip",
        "pip": "litellm[proxy]",
        "kurulum_sonrasi": "litellm --config betikler/litellm_ucretsiz.yaml  →  http://localhost:4000"
      },
      {
        "id": "free-llm-list",
        "ad": "Ücretsiz Yapay Zekâ API Listesi",
        "ozet": "Güncel ücretsiz LLM API'leri ve limitleri listesi. Yeni anahtar almak için başvuru kaynağı.",
        "repo": "mnfst/awesome-free-llm-apis",
        "yildiz": 15126,
        "lisans": "CC0-1.0",
        "tur": "veri"
      },
      {
        "id": "edge-tts",
        "ad": "Ücretsiz Seslendirme (Türkçe dahil)",
        "ozet": "Microsoft Edge'in doğal sesleri, anahtar gerekmez. Türkçe: tr-TR-AhmetNeural, tr-TR-EmelNeural.",
        "repo": "rany2/edge-tts",
        "yildiz": 12785,
        "lisans": "LGPL-3.0",
        "tur": "pip",
        "pip": "edge-tts",
        "kurulum_sonrasi": "edge-tts --voice tr-TR-EmelNeural --text \"Merhaba\" --write-media ses.mp3"
      },
      {
        "id": "faster-whisper",
        "ad": "Ücretsiz Altyazı / Konuşmadan Yazıya",
        "ozet": "Bilgisayarında çalışan hızlı Whisper. Videodan altyazı çıkarır, internet ve anahtar gerekmez.",
        "repo": "SYSTRAN/faster-whisper",
        "yildiz": 27452,
        "lisans": "MIT",
        "tur": "pip",
        "pip": "faster-whisper"
      },
      {
        "id": "pollinations",
        "ad": "Ücretsiz Görsel ve Metin Üretimi",
        "ozet": "Anahtarsız (veya ücretsiz anahtarla) görsel ve metin üretimi. Küçük resim (thumbnail) ve gönderi görselleri için.",
        "repo": "pollinations/pollinations",
        "yildiz": 5369,
        "lisans": "MIT",
        "tur": "veri"
      }
    ]
  }
]
