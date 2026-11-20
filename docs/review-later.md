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

## Venter på brugeren
- [ ] Tekster skrevet af Claude – godkend/ret: forsidens genvejstekster og "912 – og plads til flere",
      avisbeskrivelserne, introteksterne øverst på hver side, Foreninger-introen.
- [ ] Dagplejen Baghaven: privat Gmail-adresse står på siden (stod også på den gamle side) – OK?
- [ ] Krak-linket (Als Fjernvarmeværk) blokerer automatiske tjek, men virker formentlig i browseren.
- [ ] Om Byen: "912 indbyggere (2024)" – opdatér hvert år.

## Til go live (fase 6)
- [ ] `posts_per_page` = 9 skal også sættes på live.
- [ ] Alt-tekster i mediebiblioteket skal med over.
