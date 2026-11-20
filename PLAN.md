# Plan: Fra Elementor til eget blok-tema ("alsby")

Besluttet 20/11-2026. Vi bygger alt lokalt på `alsbylocal.local`, lægger det på live, når det er
færdigt, og slår derefter Elementor fra. Kun brugeren og Claude redigerer sitet.

## Udgangspunkt (kortlagt 20/11)

| Hvad | Antal | Bemærkning |
|---|---|---|
| Udgivne sider | 18 | 15 bygget i Elementor, 3 tomme menu-overskrifter |
| Forsiden (Velkommen) | 1 | 83 KB Elementor-data, langt den største |
| Nyhedsindlæg | 36 | 31 i Elementor, næsten kun tekst + billeder |
| Footer | 1 | Elementor-skabelon (ID 194) |
| Menu | 1 | "Standard Menu", 18 punkter |
| Medier | 242 | Bliver liggende – intet skal flyttes |

**Elementor-widgets i brug (sider + footer):** overskrift 42, tekst 41, billede 39, skillelinje 22,
afstand 13, ikon 10, knap 9, ikonboks 7, ankre 7, tekstblok 7, sociale ikoner 6, ikonliste 6,
faneblade 4, HTML 4, video 2, billedkarrusel 2, tæller 2, harmonika 1, Google Maps 1,
kontaktformular (CF7) 1, nyhedsgitter 1, skrive-effekt-overskrift 1.

Alt kan laves med WordPress' egne blokke, undtagen faneblade, karrusel og tæller. Dem bygger vi
som små blokmønstre i temaet.

## Faser

| # | Fase | Indhold | Kvote |
|---|---|---|---|
| 0 | **Fundament** | git i projektmappen. Temaet `alsby` ligger i projektmappen og er linket ind i LocalWP. `theme.json` med palet, DM Sans, afstande og skriftstørrelser. Phosphor-ikoner. Mål sidens hastighed nu, så vi kan sammenligne. | Lav |
| 1 | **Rammen** | Header med menu og søgning, footer, skabeloner til nyhed, nyhedsarkiv, side, 404 og søgeresultater. Temaet aktiveres lokalt; Elementor-sider vises stadig inde i den nye ramme. | Mellem |
| 2 | **Forsiden** | Velkommen bygges om som blokke. Den største enkeltopgave. | Høj |
| 3a | **Simple sider** | Aviser, Kalender, Links, Vandrestier, Overnatning, Nyttig Info, Institutioner, Oplevelser, Om alsby.dk | Mellem |
| 3b | **Tunge sider** | Om Byen, Fremtidsvisioner (faneblade, harmonika), Kontakt (formular + kort) | Mellem–høj |
| 4 | **Nyheder** | De 31 Elementor-indlæg omdannes med et script (tekst/billeder → blokke), ikke i hånden. Stikprøver bagefter. | Lav |
| 5 | **Oprydning** | Slå fra lokalt: Elementor, Essential Addons, PDF Viewer for Elementor, Futurio Extra, Futurio. Mål hastigheden igen. | Lav |
| 6 | **Go live** | Fuld backup af live → frys ændringer på live → flyt tema + indhold → tjek alle sider → slå Elementor fra på live. Hver handling på live bekræftes særskilt (Regel 2). | Mellem |

**Kvote:** Fase 2 og 3b tages hver for sig i et frisk 5-timers vindue. Fase 0+1 kan tages sammen.
Efter hver fase: én skærmbillede-runde (desktop + mobil) og en kort status her i filen.

## Regler under ombygningen

- **Hver side tages backup af, før den ombygges** (`backups/`), og den gamle Elementor-version kan
  altid gendannes, indtil fase 5.
- **Ingen nye indlæg/ændringer på live-sitet** mens vi bygger – ellers skal de flyttes med over i fase 6.
- Kun palet-farverne, DM Sans og Phosphor bruges (se CLAUDE.md, Design-beslutninger).
- Temaet versionsstyres i git; hver fase afsluttes med et commit.

## Status

- [x] Fase 0 – Fundament (20/11): git, tema-skelet `theme/alsby` (linket ind i LocalWP, ikke aktiveret), `theme.json` med ny palet + DM Sans (lokal, variabel) + skala, Phosphor i editoren, hastighed målt (`docs/performance-baseline.md`)
- [x] Fase 1 – Rammen (20/11): sticky header (ordmærke "Als By.", menu fra wp_navigation 4182, orange Billetsalg-knap, mørkegrøn mobilmenu), mørkegrøn footer, skabeloner (side, nyhed, nyhedsoversigt, arkiv, søgning, 404). Temaet er aktiveret lokalt. NB: LocalWP skal have adgang til Skrivebordet (macOS), ellers hænger PHP.
- [x] Fase 2 – Forsiden (20/11, første version): blokke i `content/front-page.html` (kilden – opdater siden med `./bin/wp post update 1532 content/front-page.html`), skabelon `front-page.html`. Sektioner: hero med panorama + 912 indbyggere, 8 genveje, 3 seneste nyheder, lysegrønt oplevelses-banner, hverdagskort (Als Hallen, Havbakkebussen, stadion, aviser), mørkegrøn fremtidsvisioner + video (youtube-nocookie), galleri. Elementor slået fra på siden; backup i `backups/2026-11-20-frontpage/`. Afventer brugerens godkendelse.
- [x] Fase 3a – Simple sider (20/11): Aviser, Kalender (Conventus-script bevaret), Links (testside), Vandrestier, Overnatning, Nyttig Info (112-boks + foldeblokke), Institutioner (kort), Oplevelser (hurtignavigation + sektioner), Om alsby.dk. Bygges med `python3 -I tools/build_phase3a.py` → `content/pages/`, lægges ind med `tools/apply_pages.sh` (bruger --user=1, så scripts bevares). Backups i `backups/2026-11-20-phase3a/`.
- [x] Fase 3b – Tunge sider (20/11): Om Byen og Fremtidsvisioner (sektioner + hurtignavigation, generel konverter `tools/elementor_linear.py`), Kontakt (CF7-formular stylet, OpenStreetMap i stedet for Google Maps). `python3 -I tools/build_phase3b.py`. Backups i `backups/2026-11-20-phase3b/`. Åbne tekst/link-spørgsmål samles i `docs/review-later.md`.
- [x] Fase 4 – Nyheder (20/11): alle 35 Elementor-indlæg konverteret med `python3 -I tools/build_news.py` + `tools/apply_posts.sh` (tabeller, PDF'er og gallerier med). Nyhedskort med ens ramme, 9 pr. side. Backups i `backups/2026-11-20-phase4/`.
- [x] Fase 5 – Oprydning (20/11, lokalt): Elementor, Essential Addons og Futurio Extra var allerede slået fra. Slået fra nu: Photo Gallery, PDF Viewer for Elementor, Feed Them Social, Gallery Custom Links, Coming Soon, WP Reset (liste før i `backups/2026-11-20-phase5/`). CF7 kun på sider med formular. Hastighed: forsiden 47→22 requests, 1.585→974 KB (`docs/performance-baseline.md`).
- [ ] Fase 6 – Go live – **venter: brugeren siger til (20/11: "vi skal have arbejdet en del på siden inden da")**
