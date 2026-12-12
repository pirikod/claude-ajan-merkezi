export type Arac = {
  id: string
  ad: string
  ozet: string
  repo: string
  yildiz: number
  lisans: string
  tur: string
  komut?: string
  pip?: string
  kurulum_sonrasi?: string
}

export type Kategori = {
  id: string
  baslik: string
  aciklama: string
  araclar: readonly Arac[]
}

export type YuklemeModu = 'sor' | 'otomatik'

declare module 'claude-code' {
  interface PluginState {
    'ajan-merkezi': {
      acik: Shaped<string>
      mod: Shaped<YuklemeModu>
    }
  }
}
