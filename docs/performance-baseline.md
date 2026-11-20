# Hastighed før ombygningen (Elementor + Futurio)

Målt 20/11-2026 på den lokale kopi (`alsbylocal.local`) med Playwright/Chrome, ukomprimerede størrelser.
Tiderne er lokale og siger ikke meget om live; **antal filer og KB er det, vi sammenligner på**.

| Side | Requests | I alt | HTML | CSS | JS | Fonte | Billeder | DOM-elementer | LCP |
|---|---|---|---|---|---|---|---|---|---|
| Forside | 47 | 1.585 KB | 52 KB | 12 filer / 501 KB | 18 / 458 KB | 1 / 75 KB | 13 / 499 KB | 365 | 908 ms |
| Kontakt | 36 | 644 KB | 44 KB | 12 / 501 KB | 18 / 22 KB | 1 / 75 KB | 1 / 2 KB | 205 | 1.364 ms |
| Fremtidsvisioner | 42 | 3.316 KB | 61 KB | 12 / 501 KB | 18 / 22 KB | 1 / 75 KB | 8 / 2.656 KB | 372 | 516 ms |
| Nyhed (Als Gymnastikforening) | 39 | 687 KB | 44 KB | 12 / 501 KB | 20 / 65 KB | 1 / 75 KB | 1 / 2 KB | 211 | 420 ms |

**Iagttagelser**
- **501 KB CSS på hver eneste side** (Elementor, Font Awesome, Futurio, Essential Addons, Photo Gallery m.fl.),
  uanset hvor lidt siden indeholder. Det er det største sted at spare.
- 18–20 JavaScript-filer på hver side, også på rene tekstsider.
- Fremtidsvisioner har 2,6 MB billeder – de skal skaleres ned/konverteres til WebP i fase 3b.

## Efter ombygningen (20/11, fase 5)

Nyt blok-tema `alsby`, Elementor/Essential Addons/Futurio Extra slået fra, samt Photo Gallery,
PDF Viewer for Elementor, Feed Them Social, Gallery Custom Links, Coming Soon og WP Reset.
Contact Form 7 indlæses kun på sider med en formular. Målt i Chrome, 1440×900, uden cache.

| Side | Requests | I alt | CSS-filer | JS-filer | DOM-elementer | LCP |
|---|---|---|---|---|---|---|
| Forside | 22 (før 47) | 974 KB (før 1.585) | 6 (før 12 / 501 KB) | 6 (før 18) | 384 | 664 ms (før 908) |
| Kontakt | 23 (før 36) | 361 KB (før 644) | 5 | 10 (CF7) | 272 | 368 ms (før 1.364) |
| Fremtidsvisioner | 21 (før 42) | 2.363 KB (før 3.316) | 5 | 6 | 449 | 248 ms (før 516) |
| Nyhed (Super vellykket aften …) | 24 | 1.064 KB | 5 | 6 | 257 | 392 ms |

Nyheden er ikke den samme som i førmålingen. Vægten skyldes nu næsten kun billederne – næste
gevinst er at komprimere de store originalbilleder (fx på Fremtidsvisioner).
