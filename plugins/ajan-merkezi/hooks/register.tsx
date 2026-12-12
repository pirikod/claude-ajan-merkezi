import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Arac, YuklemeModu } from '../types'
import { KATALOG } from './katalog'

const PANE = 'ajan-merkezi'
const BASLIK = 'Ajan Merkezi'

// Açık kategori ('' = hepsi kapalı) ve yükleme modu.
const acik = atom({ plugin: 'ajan-merkezi', key: 'acik' } as const, 'youtube', { shape: 'acik-1' })
const mod = atom({ plugin: 'ajan-merkezi', key: 'mod' } as const, 'sor' as YuklemeModu, { shape: 'mod-1' })

const yildizYaz = (n: number) =>
  n >= 1000 ? `★${(n / 1000).toFixed(n >= 10000 ? 0 : 1)}k` : n > 0 ? `★${n}` : ''

const MOD_ACIKLAMA: Record<YuklemeModu, string> = {
  sor: 'yüklemeden/paylaşmadan önce bana göster ve onay iste (--mod sor)',
  otomatik: 'onay sormadan otomatik yükle/paylaş (--mod otomatik)',
}

/** Bir araca basıldığında Claude'a giden istem. */
function istem(arac: Arac, yukleme: YuklemeModu): string {
  const bas = `[Ajan Merkezi] "${arac.ad}"`
  const ortak =
    `Ücretsiz API geçiş mantığını kullan (repo kökündeki .env; sıra betikler/ucretsiz_api.py içinde). ` +
    `Eksik ücretsiz anahtar varsa .env.ornek'e göre nereden alacağımı adım adım anlat. ` +
    `Yükleme/paylaşım modu: ${MOD_ACIKLAMA[yukleme]}. Bana Türkçe ve sade anlat.`
  switch (arac.tur) {
    case 'betik':
      return `${bas} betiğini çalıştırmak istiyorum. Komut şablonu: \`${(arac.komut ?? '').replace('--mod sor', `--mod ${yukleme}`)}\`. ` +
        `Önce gerekli bilgileri (konu, kanal, platform vb.) bana sor. ${ortak}`
    case 'skill':
    case 'istem':
      return arac.komut ?? arac.ad
    default:
      return `${bas} aracını (github.com/${arac.repo}) kur: \`python3 betikler/kur.py kur ${arac.id}\`. ` +
        `Kurulumdan sonra yapılandır${arac.kurulum_sonrasi ? ` (not: ${arac.kurulum_sonrasi})` : ''} ` +
        `ve ilk kullanımı birlikte yapalım. ${ortak}`
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'ajan-merkezi',
      description: 'Ajan Merkezi yan panelini aç (YouTube, sosyal medya, uygulama, ücretsiz API)',
    })
    void $.ui.open({ id: PANE, title: BASLIK })
    return next(e)
  })

  on('command.run', { command: 'ajan-merkezi' }, async $ => {
    await $.ui.open({ id: PANE, title: BASLIK })
    return { text: 'Ajan Merkezi paneli açıldı.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button, Link } = $.ui.resolve(e)
    const acikId = await read($, acik)
    const yukleme = await read($, mod)
    const gonder = (metin: string) => void $.prompt.submit({ text: metin })

    return (
      <Box flexDirection="column" gap={1}>
        <Box flexDirection="column">
          <Text bold>🤖 Ajan Merkezi</Text>
          <Text dimColor>Bir araca bas: Claude kurar, ayarlar ve birlikte çalıştırırsınız.</Text>
        </Box>

        <Box flexDirection="row" gap={1}>
          <Text>Yükleme:</Text>
          <Button
            key="mod-sor"
            variant={yukleme === 'sor' ? 'primary' : undefined}
            onPress={() => update($, mod, () => 'sor' as YuklemeModu)}
          >
            ✋ Onay sor
          </Button>
          <Button
            key="mod-otomatik"
            variant={yukleme === 'otomatik' ? 'primary' : undefined}
            onPress={() => update($, mod, () => 'otomatik' as YuklemeModu)}
          >
            ⚡ Otomatik
          </Button>
        </Box>

        <Box overflowY="scroll" flexDirection="column" gap={1}>
          {KATALOG.map(kat => {
            const acikMi = kat.id === acikId
            return (
              <Box key={kat.id} flexDirection="column">
                <Button
                  key={`kat-${kat.id}`}
                  plain
                  onPress={() => update($, acik, simdiki => (simdiki === kat.id ? '' : kat.id))}
                >
                  {acikMi ? '▾' : '▸'} {kat.baslik} <Text dimColor>({kat.araclar.length})</Text>
                </Button>
                {acikMi && (
                  <Box flexDirection="column" paddingLeft={2} gap={1}>
                    <Text dimColor>{kat.aciklama}</Text>
                    {kat.araclar.map(arac => (
                      <Box key={arac.id} flexDirection="column">
                        <Button key={`arac-${arac.id}`} plain onPress={() => gonder(istem(arac, yukleme))}>
                          <Box flexDirection="column">
                            <Text bold>
                              {arac.ad} <Text dimColor>{yildizYaz(arac.yildiz)}</Text>
                            </Text>
                            <Text dimColor>{arac.ozet}</Text>
                          </Box>
                        </Button>
                        {arac.repo !== '' && (
                          <Link href={`https://github.com/${arac.repo}`} label={`GitHub: ${arac.repo}`} />
                        )}
                      </Box>
                    ))}
                  </Box>
                )}
              </Box>
            )
          })}
        </Box>

        <Box flexDirection="column">
          <Button
            key="api-ayar"
            onPress={() =>
              gonder(
                '[Ajan Merkezi] Ücretsiz API anahtarlarımı ayarlamama yardım et: önce `python3 betikler/env_kontrol.py` çalıştır ' +
                  '(.env yoksa oluşturur, eksik satırları ekler, değerleri göstermez). Boş kalan her ücretsiz anahtarı nereden ' +
                  'alacağımı tek tek anlat (anahtarı sohbete değil .env dosyasına yazacağım), sonra `python3 betikler/ucretsiz_api.py --test` çalıştır.',
              )
            }
          >
            🔑 Ücretsiz API anahtarlarını ayarla
          </Button>
          <Button key="liste" plain onPress={() => gonder('`python3 betikler/kur.py liste` çalıştır ve sonucu bana özetle.')}>
            📋 Tüm araçları listele
          </Button>
        </Box>
      </Box>
    )
  })
}
