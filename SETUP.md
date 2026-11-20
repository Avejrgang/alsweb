# Opsætning: Claude Code → WordPress + Elementor

Tjekliste. Tag ét trin ad gangen og sig til undervejs — jeg kan ikke klikke i
LocalWP eller WordPress-admin for dig, men alt der kan laves i terminalen klarer jeg.

> **Rettelser til den gamle tjekliste:** Automattics `wordpress-mcp` blev arkiveret
> i september 2026 og frarådes nu. Den officielle afløser hedder **MCP Adapter**
> (`WordPress/mcp-adapter`). Trinnene nedenfor er den nuværende, officielle vej.
>
> **Versioner (verificeret 18/11-2026):** WordPress 7.1.4 ✅ · Elementor 4.4.1 ✅

---

## Trin 0 — Node i din PATH  *(dig, 10 sekunder)*

Node v26.13.1 er installeret i `~/.local/opt/node`, men din terminal kender den
ikke endnu. Kør denne linje én gang:

```sh
echo 'export PATH="$HOME/.local/opt/node/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

Jeg forsøgte selv, men blev blokeret af sikkerhedsfilteret — ændringer i din
shell-profil skal du godkende. Tjek bagefter med `node -v` (skal give `v26.13.1`).

Node bruges ikke til WordPress-delen, men til Elementor-MCP'en i trin 8.

## Trin 1 — Backup af live-sitet  *(dig)*

Før noget som helst andet. Både **filer og database**. Brug hostens backup-funktion
eller et plugin som UpdraftPlus. Tjek at backup-filen faktisk er downloadet og har
en fornuftig størrelse — en backup du ikke har set, er ikke en backup.

## Trin 2 — Tjek WordPress-versionen  ✅ *færdig: WP 7.1.4, Elementor 4.4.1*

Log ind på live-sitet → **Kontrolpanel → Opdateringer**.

**MCP Adapter kræver WordPress 6.9 eller nyere.** Kører sitet en ældre version, skal
det opdateres først — og det gør vi på den lokale kopi, ikke på live. Noter også
Elementor-versionen (**Plugins**-siden) mens du er der.

Sig hvilke versioner du ser, så planlægger vi derfra.

## Trin 3 — LocalWP  ✅ *færdig 18/11: importeret via terminal (uden om All-in-One WP Migration)*

1. Hent LocalWP: https://localwp.com (gratis, kræver ingen konto)
2. Installér og start den.
3. Træk en kopi af live-sitet ned. Nemmeste vej: installér **All-in-One WP Migration**
   på live, eksportér til en fil, og importér den i LocalWP.
4. Giv sitet domænet **`alsbylocal.local`** — så passer det med den `.mcp.json`, jeg har
   lavet. Vælger du et andet navn, retter jeg filen.

## Trin 4 — Bruger til Claude  ✅ *færdig 18/11 via terminal*

1. **Brugere → Tilføj ny**: brugernavn `claude-editor`, rolle **Redaktør/Editor**.
   Ikke administrator — så kan jeg ikke komme til at deaktivere plugins eller
   ændre indstillinger ved et uheld.
2. Log ind som den bruger → **Brugere → Profil** → rul ned til
   **Applikationsadgangskoder**.
3. Navngiv den `Claude Code` og tryk **Tilføj**. Kopiér koden med det samme —
   den vises kun én gang. Den ser ud som `abcd EFGH 1234 ijkl MNOP 5678`.

Kom den ikke ind til mig i chatten. Kør i stedet denne i terminalen — så bliver den
kodet og lagt det rigtige sted, uden at stå i klartekst nogen steder:

```sh
cd ~/Desktop/AlsBy_Web
printf 'claude-editor:HER INDSÆTTER DU KODEN' | base64 | tr -d '\n' > /tmp/wpauth
echo "WP_MCP_AUTH=$(cat /tmp/wpauth)" > .env && rm /tmp/wpauth
```

## Trin 5 — MCP Adapter-pluginnet  ✅ *færdig 18/11 via terminal*

**Plugins → Tilføj nyt** → søg efter **"MCP Adapter"** → Installér → Aktivér.
Aktuel version er 0.7.1. Pluginnet tilføjer ingen nye skærme i wp-admin — det er
kun en motor, der lytter.

> Hent den **fra WordPress.org, ikke fra GitHub**. GitHub-versionen mangler filer
> og virker ikke.

## Trin 6 — Forbind Claude Code  ✅ *færdig 18/11 via terminal*

Når trin 3–5 er på plads, siger du til. `.mcp.json` ligger allerede klar — jeg
tester forbindelsen og retter til, hvis noget driller.

## Trin 7 — Afprøvning  *(os sammen)*

Vi starter med at **læse**: få mig til at liste sider og indlæg. Først når det er
stabilt, prøver vi at ændre noget — og det bliver en testside, ikke forsiden.

## Trin 8 — Elementor  *(bagefter)*

MCP Adapter eksponerer kun de "abilities", WordPress-kernen og plugins registrerer.
Til Elementor er der tre kandidater, som vi vurderer, når trin 1–7 kører:

- **Elementors officielle MCP** — kræver deres AI-plugin *Angie*.
- **`msrbuilds/elementor-mcp`** — plugin der har MCP Adapter indbygget.
- **MCP API for Elementor** (NorseGaud) — registrerer 24 Elementor-abilities i
  Abilities API, når MCP Adapter er aktiv. Passer direkte på vores opsætning.

Vi tester på den lokale kopi først.

---

## Det vigtigste at vide om sikkerhed

- Et Application Password giver **fuld adgang til sitet med den brugers rettigheder**.
  Behandl det som et kodeord. Skal det lukkes ned, slettes det under
  **Brugere → Profil**, og adgangen er væk med det samme.
- Jeg handler som `claude-editor`-brugeren. De rettigheder rollen har, har jeg —
  hverken mere eller mindre. Derfor Editor og ikke Administrator.
- Når vi på et tidspunkt peger på live-sitet, kræver WordPress **HTTPS**.
  Lokalt er HTTP fint.
- En ændring gennem MCP ændrer sitet præcis som et klik i wp-admin ville.
  Der er ingen fortrydelsesknap ud over vores backups.
