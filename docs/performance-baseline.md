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
