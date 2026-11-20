# Til gennemgang (tekster, links, indhold)

Gennemgået 20/11. Linktjek af alle 80 links i indholdet: 60 OK, døde rettet eller fjernet.

## Løst 20/11
- [x] Links-siden (2189, testside) flyttet til papirkurven.
- [x] 4 private nyheder beholdes private.
- [x] Døde links fjernet (teksten står): helberskov.eu, ibaghaven.dk, kaempemoeller-alsenge.dk, VisitMariagerfjord-PDF,
      gamle KU/AU-profiler, coronatest-side, kommunens vindmølleside. Listen står i `tools/blocks.py` (DEAD_LINKS).
- [x] Nye adresser: Als Kro → alskrobad.dk, Als Kirke → alskirke.dk, Regionsklinik → regionsklinikker.rn.dk.
- [x] Fremtidsvisioner: note øverst om at planen er fra 2017–2022.
- [x] Havbakkebussen-kortet på forsiden linker til nyheden "Havbakkebussen".
- [x] Billetsalg-titlen skrevet med små bogstaver.
- [x] Alt-tekst på 44 billeder (sider + mediebibliotek), kilde: `content/alt-texts.json`.
- [x] Skabelonrest `elementor_header_footer` fjernet fra Nyheder (56).

- [x] Claudes tekster godkendt af brugeren (20/11).
- [x] Baghavens Gmail-adresse må blive stående (20/11).
- [x] Indbyggertal hentes automatisk fra Danmarks Statistik (BY1, Als 846-10626) via shortcode
      `[alsby_population]` / `[alsby_population part="year"]` – forside og Om Byen. Cache 1 uge.

## Venter på brugeren
- [ ] Krak-linket (Als Fjernvarmeværk) blokerer automatiske tjek, men virker formentlig i browseren.

## Til go live (fase 6)
- [ ] `posts_per_page` = 9 skal også sættes på live.
- [ ] Alt-tekster i mediebiblioteket skal med over.
- [ ] Menuen (wp_navigation 4182) har fået links på alle undermenupunkter 20/11 – ligger i databasen, skal med over.
