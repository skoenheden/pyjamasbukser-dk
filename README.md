# pyjamasbukser.dk

SEO/GEO-side der sammenligner pyjamasbukser og sender trafik videre til Boom Butiks Bomuldsbukser
(boombutik.dk/products/bomuldsbukser, UTM `utm_source=pyjamasbukser.dk`). Sitet har sin egen identitet, men oplyser kort, at Boom Butik driver det: ved produktkortet, under sammenligningstabellen, i footeren og på /om. Den oplysning må ikke fjernes (markedsføringslovens regler om skjult reklame).

- `content/site.json` - Boom-fakta (pris, fragt, retur, anmeldelser)
- `content/brands.json` - sammenligningstabellen. Kun verificerede tal, ellers "ikke oplyst"
- `content/articles/*.html` - én fil pr. side, JSON-front-matter i første HTML-kommentar
- `content/backlog.json` - kø af kommende artikler, som den ugentlige opgave tager fra
- `content/indexnow.key` - offentlig ejernøgle til IndexNow (Bing m.fl.). Send ændrede adresser til api.indexnow.org efter udgivelse
- `python3 build.py` bygger til `docs/`, `--check` validerer kun

Deploy: `docs/` (GitHub Pages med CNAME, eller upload til cPanel-mappen /pyjamasbukser.dk - `.htaccess` er med).

Agentregler for copy, schema og indhold ligger i [AGENTS.md](AGENTS.md). Overblik over hele Skoenheden ligger i [OVERBLIK.md](https://github.com/skoenheden/skoenheden/blob/main/OVERBLIK.md).

## Delingsbillede

Ret teksten i [sharing-card.svg](sharing-card.svg), og dan kortet med `cairosvg sharing-card.svg -o assets/og-image.png` med DejaVu Serif og Liberation Sans installeret. Kontrollér teksten i PNG-filen, og kør derefter det normale byg. Kortet er fælles for alle sider.
