# AlsBy Web — WordPress-site for byen

## Om projektet
Jeg (brugeren) er administrator for byens hjemmeside. Sitet kører **WordPress** med
**Elementor** som front-end designværktøj. Målet er at kunne designe og redigere sitet
gennem Claude Code i stedet for at klikke rundt i WordPress-admin og Elementor.

Opsætningen er en lokal kopi i **LocalWP** + MCP-servere, der giver Claude adgang til
WordPress' REST API og Elementors sidedata.

---

## Regel 1: Vi må ikke overskride vores Pro-plan

Dette er den vigtigste regel i projektet. Pro-planen har et **5-timers vindue** og et
**7-dages vindue**, og vi skal holde os inden for begge.

**Statuslinjen nederst i terminalen viser forbruget live** (`~/.claude/statusline.py`):
`5t` er 5-timers vinduet, `7d` er 7-dages vinduet. Grøn under 60%, gul 60–80%, rød over 80%.

Claude skal følge disse grænser:

- **Over 80% i et vindue:** Stop med at starte nye opgaver. Gør den igangværende opgave
  færdig, fortæl mig hvor vi er, og spørg om vi skal fortsætte eller vente på reset.
- **Over 90%:** Stop helt. Skriv hvad der mangler, så vi kan tage det efter reset.
- **Spørg før dyre operationer.** Det gælder subagenter (`Agent`-værktøjet),
  `/code-review` på niveauet `max` eller `ultra`, og fuld gennemlæsning af store filer
  eller plugin-mapper.

Sådan holder Claude forbruget nede i det daglige:

- Læs **målrettet**: `grep`/`sed -n '100,200p'` frem for at læse hele filer, og læs aldrig
  en fil igen, som allerede er i samtalen.
- Hold dig fra `wp-content/plugins/` og `wp-includes/` medmindre det er nødvendigt —
  det er titusindvis af filer, vi ikke selv har skrevet.
- **Ingen subagenter uden at spørge først.** Hver subagent starter forfra uden vores
  kontekst og koster derfor ekstra.
- Spørg om det hele på én gang frem for at stille et spørgsmål ad gangen.
- Hvis en opgave er for stor til det resterende forbrug: sig det **før** du går i gang,
  og foreslå hvordan vi deler den op.

---

## Regel 2: Live-sitet er helligt

- Vi arbejder på **den lokale LocalWP-kopi**. Live-sitet ændres kun, når jeg
  udtrykkeligt beder om det — og aldrig i samme arbejdsgang som et eksperiment.
- Før enhver ændring på live: bekræft med mig først, hver gang. Tidligere godkendelse
  gælder ikke for næste ændring.
- Destruktive handlinger (slette sider, deaktivere plugins, rydde databasetabeller)
  kræver eksplicit ja fra mig, også lokalt.
- Elementor gemmer sit layout som JSON i `_elementor_data` i databasen. Tag altid en
  kopi af den eksisterende værdi, før den overskrives.

## Regel 3: Sprog og tone
- Skriv til mig på **dansk**.
- Kode, commit-beskeder og filnavne på engelsk.

## Regel 4: GitHub følger med den lokale side
Repo: **github.com/Avejrgang/alsweb** (offentligt). Forhåndsvisning: **https://avejrgang.github.io/alsweb/**
(statisk kopi, noindex + "Forhåndsvisning"-bjælke; formularer/søgning virker ikke).

- **Hver gang en ændring af den lokale side er færdig og committet**, kører Claude
  `tools/publish_pages.sh` (brugerens beslutning 15/12-2026 – ingen ny bekræftelse nødvendig).
  Scriptet eksporterer sitet (`tools/export_static.mjs` → `_site/`), lægger kopien på branch `gh-pages`
  og pusher `main` + `gh-pages`.
- Saml flere små ændringer i samme svar til én publicering – ikke én pr. linje CSS.
- Push kun det, der er committet; scriptet stopper selv ved ucommittede ændringer eller hvis LocalWP er slukket.
- Dette gælder kun GitHub-forhåndsvisningen. **Live-sitet alsby.dk er stadig omfattet af Regel 2.**
- Repoet er offentligt: aldrig hemmeligheder, backups, `.wpress`, `wp-config.php` eller `Assets/` i git.
- Filer over 95 MB lægges ikke på GitHub; eksporten linker dem fra alsby.dk i stedet.

---

## Teknisk opsætning

| Del | Status |
|---|---|
| Node v26.13.1 | ✅ installeret i `~/.local/opt/node` |
| Statuslinje med Pro-forbrug | ✅ aktiv (`~/.claude/statusline.py`) |
| LocalWP-kopi på `http://alsbylocal.local` | ✅ importeret 18/11. Slået fra lokalt: Really Simple SSL, W3 Total Cache, 10Web Speed Optimizer, Jetpack, Elementor (+ Essential Addons, Futurio Extra), Photo Gallery, PDF Viewer for Elementor, Feed Them Social, Gallery Custom Links, Coming Soon, WP Reset (20/11). Aktivt tema: `alsby` |
| WordPress 7.1.4 / Elementor 4.4.1 | ✅ verificeret 18/11-2026 (MCP Adapter kræver WP 6.9+) |
| Bruger `claude-editor` (Editor, ID 4) + Application Password "Claude Code" | ✅ lokalt |
| **MCP Adapter** v0.7.1 → MCP-server `wordpress` | ✅ forbundet (local scope i `~/.claude.json`) |
| Elementor-MCP | ⬜ først når alt ovenstående kører — kandidater i `SETUP.md` trin 8 |

Tjeklisten med alle trin ligger i `SETUP.md`.

**Bemærk:** Automattics `wordpress-mcp` er arkiveret (sep. 2026) og må ikke bruges.
Afløseren er `WordPress/mcp-adapter`, som eksponerer
`/wp-json/mcp/mcp-adapter-default-server` og autentificerer med Application Passwords
over HTTP Basic. MCP Adapter leverer selv ingen funktioner — den videregiver kun de
"abilities", kernen og plugins registrerer.

**Vigtigt:** Application Password ligger kun i Claude Codes private local scope
(`~/.claude.json`) — aldrig i projektmappen. Tilbagekald under Brugere → claude-editor →
Applikationsadgangskoder. Et Application Password giver fuld adgang til sitet med
brugerens rettigheder — behandl det som et kodeord.

## Lokale værktøjer (LocalWP)
WP-CLI: brug **`./bin/wp`** fra projektmappen (fx `./bin/wp plugin list`). Scriptet peger på LocalWP's PHP, php.ini og wp-cli.phar.
Sitet skal køre i LocalWP, før WP-CLI eller MCP virker.

MCP-abilities lige nu: kun `core/get-site-info`, `core/get-user-info`, `core/get-environment-info`
(read-only). Elementor 4.4.1 tilbyder værktøjet `elementor-enable-elementor-abilities` —
ikke kørt endnu; spørg brugeren først, da det ændrer sitets indstillinger.

## Design-skills
- **`design-taste-frontend`** (tasteskill, `~/.claude/skills/design-taste-frontend`): bygger statiske
  HTML-sider. Arbejdsgang aftalt 18/11: byg først som HTML-prototype i projektmappen til
  godkendelse, genopbyg derefter i Elementor via MCP.
- Skill'ens **regel 9 er fraveget** for AlsBy: byens rigtige adresser, husnumre, postnumre og
  telefonnumre må og skal vises korrekt.
- **`playwright-cli`** (Microsoft, v0.1.24, global i `~/.local/opt/node`; skill i `.claude/skills/playwright-cli`):
  skærmbilleder og browsertest af `http://alsbylocal.local`. Bruger den installerede Chrome.
  **Skærmbilleder koster kvote** — tag dem ved vigtige tjekpunkter, ikke efter hver lille ændring.

## Design-beslutninger
- **Skrifttype: KUN DM Sans – overalt** (brugerens krav 26/11). Variabel font hostet i temaet
  (`theme/alsby/assets/fonts/`, sat i `theme.json`). Også tredjepartsmoduler (Conventus-kalender/billetsalg,
  formularer) tvinges til DM Sans via CSS. Eneste undtagelse: **logoet** (SVG-tegning) – rør det ikke.
  Phosphor er en ikonfont og tæller ikke. (Amatic SC fra den gamle Om Byen-side er væk med Elementor.)
- **Ingen Google Fonts fra Googles servere** (GDPR): mu-plugin `alsby-no-google-fonts.php` fjerner alle
  fonts.googleapis/gstatic-stylesheets på frontend (bl.a. Photo Gallerys Open Sans + Ubuntu). Kun lokalt indtil
  videre — kopi i `wordpress/mu-plugins/` til når det skal på live.
- **Ikoner: Phosphor** (v2.1.2, MIT; 18/11, lokalt). mu-plugin `alsby-phosphor-icons.php` tilføjer fanerne
  Phosphor / Phosphor Bold / Phosphor Fill i Elementors ikon-vælger (klasser `ph ph-*`, `ph-bold ph-*`,
  `ph-fill ph-*`), filer hostet lokalt. Alle Font Awesome-ikoner på udgivne sider er udskiftet (backups i
  `backups/2026-11-18-icons/`). Undtagelse: Futurio-temaets søgeikon (`fa fa-search`, i temaskabelonen).
  Brug **kun Phosphor** til nye ikoner. Kopi af mu-plugin i `wordpress/mu-plugins/`.
- **Farvepalet (NY, 20/11 – erstatter alt tidligere):** de gamle farver (havgrøn, guld, petroleum m.fl.)
  er helt ude og må ikke bruges.
  - Mørkegrøn `#2d371e` – footer, mørke flader og **brødtekst** (12,5:1 på hvid).
  - Lysegrøn `#d3db76` – bannerflader midt på siderne, der bryder sektionerne op.
  - Orange `#ffab00` – små highlights (knapper, mærkater, prikker, understregninger).
  - Hvid `#ffffff` – baggrund.
  - **Kontrastregler:** orange ALDRIG som tekst/ikon på hvid (1,9:1) eller lysegrøn (1,3:1); orange er
    fint på mørkegrøn (6,6:1) og som baggrund med mørkegrøn tekst. Aldrig hvid tekst på orange.
- **Ingen farvede kantstriber på kort/bokse** (20/11, brugerens ønske): ingen `border-top`/`border-left` i
  farve som pynt øverst eller i siden af kort, kasser eller fliser. Kort afgrænses med neutral kant eller flade.
- **Links uden understregning** (26/11, brugerens ønske): ingen `text-decoration` på links. Hover i dropdown-menuen
  og i footeren = gul (`accent`) tekst; i footeren også fed. Topmenuens punkter + pil bliver også gule ved hover –
  også på den hvide header (brugerens bevidste undtagelse fra kontrastreglen, kun hover). Pile: mørkegrønne på hvid
  header, lysegrønne over videoen. "Læs mere"-links (`.fp-more`) og avislinks (`.fp-links`, med pil) bliver også
  gule ved hover (samme undtagelse). Links i brødtekst: **fed** + lille ↗ efter eksterne links (CSS-maske), gule ved hover.
- **Indbyggertal** (20/11): hentes fra Danmarks Statistik, tabel BY1, Als = `84610626`, via shortcode
  `[alsby_population]` (+ `part="year"`) i temaets `functions.php`. Skriv aldrig tallet ind i hånden.
- Nyt design i eget blok-tema `alsby` (se `PLAN.md`). Elementor udfases; rør ikke Elementor-kittets farver.
  Temaet ligger i **`theme/alsby/`** i projektmappen og er symlinket ind i LocalWP's `wp-content/themes/alsby`.
  Design-tokens (farver, DM Sans, skriftstørrelser, afstande, radius) ligger i `theme/alsby/theme.json` – brug presets, ikke hårde værdier.
- **Header-skifter** (20/11): forsiden har to toppe – video (`AlsbyHeader_WEB.mp4/.webm` i mediebiblioteket, autoplay +
  muted + loop; pauseknap fjernet 20/11 efter ønske – reduceret bevægelse respekteres stadig) og klassisk. Knap nederst til venstre skifter (gemmes i `localStorage`, standard = video).
  Slås fra med `ALSBY_HEADER_SWITCH` i `functions.php`. Beslut før go live, om knappen skal blive.
- **Logo + favicon** (V2 fra 26/11: anker i lysegrønt kvadrat + "ALS"): logoet indsat inline i header og footer
  (erstatter site-title via filter i `functions.php`; fil `theme/alsby/assets/alsby-logo.svg`, viewBox beskåret til
  indholdet så det flugter med tekst; originaler i `assets/brand/`). "ALS" er hvid på mørk baggrund/video og mørkegrøn
  på hvid header (CSS-variabel `--logo-text`); kvadratet (`#d7dd79`) og ankeret (`#343e1e`) har faste farver.
  Nye versioner: `python3 -I tools/build_logo.py`, beskær derefter viewBox og lav PNG-favicons igen.
  Favicon: `assets/favicon.svg` (= ALSbyFAV_V2) + PNG-fallbacks; gamle Site Icon (613) vises ikke, men er ikke slettet.