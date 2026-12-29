<p align="center">
  <img src="assets/profile-banner.svg" alt="ceminson — Local-First AI Agent Systems" width="900" />
</p>

Google Antigravity ve Claude Code icin **sifir harici bagimlilikli, yerel calisan, testli ve MIT lisansli** mikro araclar gelistiriyorum. *Ciddi muhendislik, akilda kalan isimler.*

### Acik Kaynak Seri

| Repo | Motto | Ne Cozer? | Durum |
|---|---|---|---|
| **[kvkk-ai-guard](https://github.com/ceminson/kvkk-ai-guard)** | *"Nobody's gonna know. / They're gonna know."* | Antigravity ve Claude Code icin TCKN (Mod-11), TR IBAN (Mod-97), Luhn kart, TR cep telefonu ve ozel yasakli liste `PreToolUse` guvenlik duvari (fail-closed, sifir-PII log) | Yayinda (`v0.1.0` · 9/9 CI) |
| **`atma-ziya`** | *"Atma Ziyaaa!"* | Tez ve makalelerde sahte DOI, hayalet atif ve AI-slop yakalayan cevrimdisi denetci + YOKTez, DergiPark, TUIK ve PubMed/OpenAlex MCP kurucusu | Yakinda (Hafta 2) |
| **`usta-yamuk-olmus`** | *"1 piksel kaymaya red."* | HTML->PDF tasma, kirpilma, kesik kart ve `shrink-to-fit` boslugunu gercek PNG render ile yakalayan gorsel kalite kapisi | Planlandi (Hafta 3) |
| **`deli-dumrul`** | *"Gecenden 33, gecmeyenden 40 akce."* | Antigravity <-> Claude Code ayni makinede dosya kilidi, mesaj kuyrugu ve kor capraz denetim (`Author != Reviewer`) koprusu | Planlandi (Hafta 4) |
| **`always-has-been`** | *"Wait, it's all SQLite? Always has been."* | Vektor DB ve bulut masrafi olmadan 0.3 ms'de yerel SQLite FTS5 sohbet ve bilgi hafizasi | Planlandi (Hafta 5) |
| **`az-yakar-cok-kacar`** | *"Temiz kullanilmis context window."* | 200+ skill ve MCP sisirmesini aktif/pasif odalarla budayan token diyeti yoneticisi | Planlandi (Hafta 6) |
| **`literally-me-ai`** | *"He's literally me."* | Kendi tivit arsivinden sifir-bulut yerel ses ve uslup DNA'si cikaran motor | Planlandi (Hafta 7) |
| **`emynus`** | *"Not 'trust me bro' — RFC-6962 proof."* | 7 katmanli yerel epistemik cekirdek: Provenance DAG, Conformal Prediction, Mutation Gate, Privacy Vault, VOI, Quote Grounding ve Merkle Ledger | Amiral Gemisi (Final) |

### Tasarim Ilkeleri
- **Sifir Harici Bagimlilik:** Tek pakette okunup denetlenebilir saf Python standart kutuphane mimarisi.
- **Once Kanit (Verification First):** Her repo Ubuntu, macOS ve Windows uzerinde otomatik CI matrisiyle yayinlanir.
- **Yerel ve Gizlilik Oncelikli:** Telemetri yok, kisisel veri buluta gitmez.
