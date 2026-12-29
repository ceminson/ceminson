<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg" />
    <img src="assets/hero-dark.svg" alt="ceminson — Law, Ottoman Archives & Local-First Instruments" width="900" />
  </picture>
</p>

<p align="center">
  <a href="https://emanetarsiv.com"><strong>emanetarsiv.com</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://x.com/ceminson"><strong>X (@ceminson)</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://github.com/ceminson/kvkk-ai-guard"><strong>kvkk-ai-guard</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#instruments"><strong>Instruments</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#pipeline"><strong>Pipeline</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#index"><strong>Index</strong></a>
</p>

<br />

> **Çağrı Eminoğlu** — Avukat, Osmanlı arşivi ve soy tarihi araştırmacısı ([emanetarsiv.com](https://emanetarsiv.com)), İstanbul.
> Hukuk pratiği ve yüzyıllık arşiv defterleri aynı disiplini ister: müvekkil verisi buluta çıkmaz, belgesiz satır yazılmaz, kanıtsız iddia teslim edilmez. Günlük çalışmada fiilen kullandığım yerel doğrulama ve gizlilik araçlarını sıfır bağımlılıkla, küçük ve okunabilir MIT paketleri olarak burada paylaşıyorum.
>
> *Practicing lawyer and Ottoman archival researcher ([emanetarsiv.com](https://emanetarsiv.com)), based in Istanbul. Everything here grew out of daily practice: keeping client data off the cloud, catching fabricated citations before they ship, and working through centuries-old registers without guessing a single line.*

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/telemetry-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/telemetry-light.svg" />
    <img src="assets/telemetry-dark.svg" alt="Verification Ledger — Zero dependencies, 9/9 cross-OS CI, 100/100 pre-push gate" width="900" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/pillars-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/pillars-light.svg" />
    <img src="assets/pillars-dark.svg" alt="Three Quiet Rules: Zero Dependencies, Proof Over Prompts, Stays on the Machine" width="900" />
  </picture>
</p>

---

<a id="instruments"></a>

### Instruments

<p align="center">
  <a href="https://github.com/ceminson/kvkk-ai-guard">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/card-kvkk-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="assets/card-kvkk-light.svg" />
      <img src="assets/card-kvkk-dark.svg" alt="kvkk-ai-guard — Zero-dependency KVKK & Turkish PII PreToolUse firewall" width="49%" />
    </picture>
  </a>
  <a href="#index">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/card-emynus-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="assets/card-emynus-light.svg" />
      <img src="assets/card-emynus-dark.svg" alt="emynus — 7-Layer Epistemic Kernel" width="49%" />
    </picture>
  </a>
  <br />
  <a href="#index">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/card-trash-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="assets/card-trash-light.svg" />
      <img src="assets/card-trash-dark.svg" alt="is-it-trash — 8-engine pre-push GitHub repo auditor" width="49%" />
    </picture>
  </a>
  <a href="#index">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/card-atma-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="assets/card-atma-light.svg" />
      <img src="assets/card-atma-dark.svg" alt="atma-ziya — Offline academic citation, fake-DOI & AI-slop auditor" width="49%" />
    </picture>
  </a>
</p>

---

<a id="pipeline"></a>

### Pipeline

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/topology-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/topology-light.svg" />
    <img src="assets/topology-dark.svg" alt="How the Local Verification Pipeline Connects" width="900" />
  </picture>
</p>

---

<a id="index"></a>

### Release Index

| # | Repository | Note | What It Does | Status |
|---:|---|---|---|---|
| `01` | **[kvkk-ai-guard](https://github.com/ceminson/kvkk-ai-guard)** | *"Nobody's gonna know. / They're gonna know."* | Mod-11 TCKN, ISO Mod-97 IBAN, Luhn & custom blocklist fail-closed `PreToolUse` firewall | **Live** · `v0.1.0` · `9/9 CI` |
| `02` | **`is-it-trash`** | *"A repo that checks repos before `git push`."* | 8-engine stdlib pre-push gate: secrets, SVG XML, blank PNGs, CI traps, email leaks & AST dep verifier | **Next** · `100/100` |
| `03` | **`atma-ziya`** | *"Aslan avladım, 2099 Nature makalesi buldum."* | Offline APA/Harvard citation & fake-DOI auditor, AI-slop radar + YÖKTez / DergiPark / TÜİK / PubMed MCP | **Staged** · `100/100` |
| `04` | **`apple-foundation-mcp`** | *"On-device Apple Silicon, zero cloud hops."* | Pure Swift zero-dependency MCP stdio server exposing Apple Intelligence `FoundationModels` + local PII mask | **In Vault** |
| `05` | **`uyap-udf-cevirici`** | *"Lossless Word ↔ UYAP `.udf`, roundtrip checked."* | Bidirectional `.docx/.doc/.rtf/.odt/.pages ↔ UYAP .udf` converter with layout fidelity & text verification | **In Vault** |
| `06` | **`deli-dumrul`** | *"Geçenden 33, geçmeyenden 40 akçe."* | Cross-agent file locking, lazy message bridge & blind cross-audit (`Author != Reviewer`) for Antigravity ↔ Claude | **Planned** |
| `07` | **`always-has-been`** | *"Wait, it's all SQLite? Always has been."* | Sub-millisecond (`0.3 ms`) local SQLite FTS5 memory across Antigravity, Claude Code, OpenCode & Codex | **Planned** |
| `08` | **`usta-yamuk-olmus`** | *"1 piksel kaymaya red."* | Computer-vision HTML→PDF & web QA gate catching dead whitespace rectangles, clipping & `shrink-to-fit` gaps | **Planned** |
| `09` | **`mavi-kirmizi-ocr-diff`** | *"Blue scan, red OCR — agreement turns black."* | Interactive optical blue/red overlay workbench exposing missed glyphs and OCR drift | **In Vault** |
| `10` | **`osmanli-tarih-cevirici`** | *"Gurre, selh, Rumi & Hijri — exact math."* | 3-way Hijri ↔ Rumi ↔ Gregorian archival calendar engine with classical Ottoman shorthand & range math | **In Vault** |
| `11` | **`az-yakar-cok-kacar`** | *"Temiz kullanılmış context window."* | Room-based MCP context-diet manager & dead-path skill linter for multi-agent setups | **Planned** |
| `12` | **`literally-me-ai`** | *"He's literally me."* | Zero-cloud local voice & style DNA engine distilled from your own archive (`tweets.js` / prose) | **Planned** |
| `13` | **`emynus`** | *"Not 'trust me bro' — RFC-6962 proof."* | 7-layer Epistemic Kernel: Provenance DAG, Split Conformal, Blind Falsifier, Vault, VOI, Reality Lock & Merkle | **Kernel** |

---

<p align="center">
  <a href="https://emanetarsiv.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/colophon-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="assets/colophon-light.svg" />
      <img src="assets/colophon-dark.svg" alt="ceminson colophon — Istanbul, emanetarsiv.com" width="900" />
    </picture>
  </a>
</p>
