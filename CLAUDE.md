# 40 Anys de Blues a Barcelona — Web

Hugo SSG per al projecte fotogràfic/biogràfic dels 40 anys de l'escena blues barcelonina.

**URL producció:** https://40anysblues.112books.eu/
**Directori web (aquest repo):** `/Volumes/1TbExt/Obsidian/hugo-websites/40anysblues-web/`
**Directori fitxes músics:** `/Volumes/1TbExt/Obsidian/Projectes/Projectes/112Books/40anysBluesBarcelona/`

---

## Arquitectura — DOS REPOS, NO UN

| Repo | Visibilitat | Contingut | Mai tocar |
|------|-------------|-----------|-----------|
| `112books/obsidian-projectes` | Privat | `_fitxes/`, `scripts/`, `docs/` | `web/` (eliminat del tracking) |
| `112books/40anysblues-web` | Públic | Tot el codi Hugo | — |

**`web/` ja NO existeix a `obsidian-projectes`** (eliminat el 2026-06-10 per evitar conflictes de merge).

---

## Font de veritat: `_fitxes/*.md`

**MAI editar `content/ca/musics/` directament.** Aquests fitxers són generats per Python.
Totes les correccions (noms de bandes, bios, dates, etc.) es fan a `_fitxes/` i es re-exporta.

### Flux complet de dades

```
obsidian-projectes/_fitxes/*.md   ← EDITAR AQUÍ
         ↓
scripts/generate-exports.py
         ↓
├── content/ca/musics/{id}/index.md   (web Hugo)
├── data/stats.yaml                   (estadístiques)
├── exports/bios-ca.rtf               (Affinity Publisher)
└── exports/musics.csv                (Affinity Data Merge)
```

### Correcció de fitxes + deploy (flux normal)

```bash
# 1. Editar fitxes a obsidian-projectes
cd /Volumes/1TbExt/Obsidian/Projectes/Projectes/112Books/40anysBluesBarcelona

# 2. Regenerar contingut web
python3 scripts/generate-exports.py

# 3. Copiar contingut generat cap al repo web
rsync -av --delete web/content/ca/musics/ \
  /Volumes/1TbExt/Obsidian/hugo-websites/40anysblues-web/content/ca/musics/
cp web/data/stats.yaml \
  /Volumes/1TbExt/Obsidian/hugo-websites/40anysblues-web/data/stats.yaml

# 4. Pujar fitxes (repo privat)
cd /Volumes/1TbExt/Obsidian/Projectes
git add Projectes/112Books/40anysBluesBarcelona/_fitxes/
git add Projectes/112Books/40anysBluesBarcelona/scripts/
git commit -m "..." && git push

# 5. Pujar web (repo públic) → CI/CD fa el deploy automàticament
cd /Volumes/1TbExt/Obsidian/hugo-websites/40anysblues-web
git add content/ca/musics/ data/stats.yaml
git commit -m "..." && git push
```

### Canvis de templates/CSS/JS (flux web)

```bash
# Editar directament a 40anysblues-web, commit i push
cd /Volumes/1TbExt/Obsidian/hugo-websites/40anysblues-web
# ... editar themes/40anys/ o content/ca/ (no musics/)
git add ... && git commit -m "..." && git push
```

### Servidor local

```bash
cd /Volumes/1TbExt/Obsidian/hugo-websites/40anysblues-web
hugo server --buildDrafts --disableFastRender
# http://localhost:1313/
```

---

## Portada del llibre: porta programada i panell lateral

Tota la informació de la presentació, la venda i la reserva del llibre viu al
parcial `themes/40anys/layouts/partials/llibre-popup.html`. Substitueix els
antics `coming-soon.html` (overlay «Pròximament») i `newsletter-popup.html`
(pestanya del butlletí), que es van eliminar.

### Comportament programat per dates

| Moment (hora de Barcelona) | Estat |
|---|---|
| Fins a `params.esdeveniment.obertura` (6/11/2026, 08:00 — avançada; el previst era 18:00) | Web tancat: només el pop-up centrat, fons fosc, desplaçament bloquejat i contingut `inert`. El pop-up no es pot tancar. |
| A partir de l'obertura | Web obert per a tothom. El panell apareix a la dreta 5 segons, s'amaga sol i queda la pestanya vertical «El llibre». |
| Segons la data | El contingut canvia sol: reserva oberta, reserva tancada, dia de la presentació (des d'una hora abans) i venda posterior. |

- El càlcul es fa al navegador amb les dates de `hugo.toml` i es revisa cada
  30 segons: si algú té la pàgina oberta quan arriba l'hora, el web s'obre i el
  text s'actualitza sol.
- Les dates són instants absoluts (acaben en `+01:00`): l'hora d'obertura és
  sempre la de Barcelona per a qualsevol visitant, sigui quina sigui la seva
  zona horària.
- Si el visitant té el rellotge desajustat, veurà l'obertura abans o després.
- Amb JavaScript desactivat no apareix la porta: el web es veu sense pop-up.

### Configuració

Les dates, els preus i les adreces són a `hugo.toml` (`[params.esdeveniment]`
i `[params.venda]`); els textos són a `themes/40anys/i18n/{ca,es,en}.toml`.
Per canviar la presentació cal tocar `inici`, `obertura`, `reserva_fins` i
`static/40anysblues.ics`. Un cop fet: commit i push; el desplegament és
automàtic i no cal tocar res el dia de la presentació.

**No hi ha venda en línia.** Tots els modes acaben en un correu a
`params.venda.email` amb l'assumpte de `params.venda.assumpte`; el paràmetre
de botiga en línia es va retirar expressament.

### Verificació abans de publicar

```bash
hugo --minify --cleanDestinationDir --baseURL 'https://40anysblues.112books.eu/'

# La porta i les dates han de sortir a l'HTML generat:
grep -o 'data-obertura=[^ >]*' public/index.html
grep -c 'lb-panel' public/index.html

# El recompte de músics ha de coincidir amb les fitxes i amb data/stats.yaml:
ls -d content/ca/musics/*/ | wc -l
grep total_musics data/stats.yaml

# Coherència de les dades i de les traduccions (també s'executa al CI):
python3 scripts/check-stats.py
python3 scripts/check-i18n.py

# Enllaços interns del web generat (també s'executa al CI):
python3 scripts/check-links.py public
```

El canvi de mode del panell es pot provar sense esperar la data: es pot simular
amb el rellotge del navegador o canviant temporalment `obertura` en local.

---

## Ús del web com a eina de revisió

El web és útil per detectar errors visualment (bandes duplicades, malnoms incorrectes, bios incompletes). El flux és:

1. Navegar el web en local → detectar error
2. Corregir a `_fitxes/{músic}.md` (obsidian-projectes)
3. Re-exportar i sincronitzar (flux de dalt)

El web **no és** l'editor — és el visualitzador de qualitat.

---

## Multilingüe (català, castellà i anglès)

- **Català (CA)** és l'idioma per defecte i viu a l'arrel (/). El castellà, a /es/, i l'anglès, a /en/.
- Els textos de la interfície són a `themes/40anys/i18n/{ca,es,en}.toml`. Cap template no ha de portar textos en català: sempre `{{ i18n "clau" }}`.
- El contingut és a `content/{ca,es,en}/` amb **les mateixes rutes i slugs** (/es/musics/..., /en/musics/...).
- Les **fotografies no es dupliquen**: les pàgines ES/EN agafen les imatges de la versió CA amb el parcial `partials/foto.html`.
- El selector d'idioma és al header, a la dreta de la cerca, i només mostra els idiomes no actius (a CA es veu «ES | EN»).
- Cada pàgina porta `hreflang` per als tres idiomes i `x-default` cap al català.
- La cerca té un índex per idioma (/index.json, /es/index.json, /en/index.json).

### Decisions de traducció (2026-11-06)

- **«Anuario del Blues»**: és el títol real de la publicació de l'SBB; es manté en
  castellà a tots els idiomes. En genèric, «l'anuari» / «el anuario» / «the yearbook»
  en minúscula.
- **«Escola de Blues de Barcelona»**: nom propi, **no es tradueix** (ni a l'anglès
  ni al castellà). Igual que «Societat de Blues de Barcelona».
- **Enllaços a la Viquipèdia** (pàgines angleses): article en anglès si existeix;
  si no, el català o el castellà. Eina: `scripts/sync-wiki-links.py`.
- **Títols d'obres** («Preses Falses», «Barnablues, la història del blues a
  Barcelona»): es mantenen en l'original, en cursiva.
- **«Els Temples» i «Els Culpables»**: es tradueixen literalment («Los Templos» /
  «The Temples», «Los Culpables» / «The Culprits»).

### Revisió de les traduccions

1. Comparar cada pàgina amb la catalana canviant d'idioma amb el selector.
2. Comprovar: noms propis, bandes, sales i entitats **sense traduir**; instruments traduïts; enllaços interns amb prefix /es/ o /en/; anys i dates intactes.
3. Les fitxes de músics **es regeneren** des de `_fitxes/`: si es corregeix una bio, cal actualitzar també `content/es/musics/{id}/` i `content/en/musics/{id}/`.

### Control de sincronització de les traduccions

`scripts/check-i18n.py` fa quatre comprovacions: que ES i EN tinguin totes les
pàgines, que el frontmatter que no es tradueix coincideixi, que els enllaços
interns portin el prefix d'idioma i que no es perdin enllaços respecte del
català. A més, desa una empremta del contingut català a
`scripts/traduccions-estat.yaml`: quan es regenera `content/ca/` i una pàgina
canvia, el control avisa que cal revisar-ne la traducció.

Un cop revisada la traducció d'una pàgina, s'actualitza l'estat:

```bash
python3 scripts/check-i18n.py              # veure què ha canviat
python3 scripts/check-i18n.py --actualitza # desar l'estat revisat
```

## Enllaços interns

- `scripts/check-links.py` revisa tots els `href` i `src` de l'HTML generat
  (cal executar `hugo` abans) i atura el CI si algun enllaç intern no resol.
  Amb el contingut actual valida més de 99.000 enllaços.
- Les llistes de taxonomia (`/bands/`, `/instruments/`) han de fer servir el
  `RelPermalink` de la pàgina del terme, no construir la URL amb el nom: els
  noms amb espais o accents generaven enllaços com
  `/bands/the%20suitcase%20brothers/` que no existeixen.
- Els enllaços a fitxes de músics i bandes han de coincidir amb el slug real
  (`/musics/david-giorcelli/`, `/musics/jose-buefingers/`,
  `/bands/los-vándalos/`). El control del CI ho detecta abans de publicar.
- Els enllaços externs i les ancores pures (`#`) se salten; els interns amb
  `#fragment` es comproven pel camí, sense el fragment.

## Estadístiques (pàgina /stats)

- Les dades **es generen al build**: `scripts/fetch-stats.py` descarrega els
  períodes d'1 dia, 7, 30, 90, 365 dies i el total de l'API de GoatCounter (token al secret
  `GOATCOUNTER_TOKEN`, mai al navegador) i escriu `static/stats-data.json`,
  que la pàgina llegeix del mateix domini. Sense CORS, sense token públic i
  sense dependre de l'API en cada visita.
- Els textos i els números surten en l'idioma de la pàgina.
- El període inclou **el dia d'avui** (abans l'últim dia quedava fora i les
  visites del dia no sortien mai).
- Els rànquings de músics i bandes fan servir els prefixos d'idioma
  (`/musics/`, `/es/musics/`, `/en/musics/`…) i els noms surten de les pàgines i
  dels termes de taxonomia del lloc, no dels slugs de la URL.
- **Dies en UTC**: GoatCounter compta els dies en UTC; el fitxer de dades també, perquè
  «Avui» coincideixi amb el panell de GoatCounter.
- **Finestra amb marge**: l'API no retorna el darrer dia quan la finestra és d'un sol dia,
  així que es demana un dia més i es filtra pel rang real.
- **Endpoint `stats/total` no fiable**: per a aquest lloc retorna zeros en dies amb visites;
  la pàgina fa servir sempre `stats/hits`.
- **Rànquing de pàgines**: la pestanya general mostra les pàgines més visitades amb el nom
  de la pàgina (tots els idiomes), no el slug.
- **QR del llibre**: el codi imprès apunta a `/?ref=llibre`. Com que GoatCounter
  no desa els paràmetres de consulta, `baseof.html` envia una visita addicional
  a `/qr-llibre` quan detecta `ref=llibre`; la pestanya QR compta aquest camí.

El workflow es torna a executar cada hora (schedule) encara que no hi hagi
canvis, de manera que les dades no queden mai massa desfasades. Si es vol
informació al segon, caldria consultar l'API des del navegador amb un token
públic, cosa que es va descartar per seguretat.

`scripts/check-stats.py` fa el mateix amb les estadístiques: comprova que
`data/stats.yaml` coincideixi amb les pàgines, els instruments, les formacions,
les ciutats i els anys del contingut. Els dos controls s'executen al CI abans de
compilar.

## SEO i cerca amb IA (GEO/AEO)

Actualitzat el 2026-11-11. L'objectiu és que el web surti quan algú busca els
músics, els grups, el projecte, «La història del blues a Barcelona», «Joan
Linux» o «fotografia de gran format», en els tres idiomes.

### Metadades

- **Un sol motor de descripcions**: `partials/seo-desc.html` retorna la
  metadescripció de qualsevol pàgina, per a `<meta name="description">`,
  `og:description` i `twitter:description`. Ordre: camp `description` del
  frontmatter; si no n'hi ha, descripció generada segons el tipus de pàgina
  (fitxa de grup, fitxa d'instrument, llista de taxonomia, llibre de la
  bibliografia) o el resum del contingut; i, com a últim recurs, la descripció
  general del lloc. Es talla a 158 caràcters.
- Les pàgines de servei (butlletí, cerca, contacte, estadístiques, visites,
  legal) porten `description` al frontmatter perquè no caiguin al text general.
- **Títols**: les fitxes d'autor porten el rol («Joan Linux, Editor i
  Fotògraf …») i les llistes de taxonomia, una formulació descriptiva
  («Grups i formacions de blues a Barcelona», «Instruments del blues a
  Barcelona»). La portada suma el tema al nom del projecte.
- `/cerca/` va amb `noindex, follow`; `/stats/` també (el defineix la seva
  plantilla).

### hreflang

- `partials/alternates.html` retorna les versions equivalents d'una pàgina i
  `baseof.html` n'escriu els `hreflang` i l'`x-default` (sempre el català).
- Els instruments es tradueixen («guitarra» / «guitar» / «armónica»), així que
  cada idioma té slugs diferents i Hugo no enllaça les traduccions sol. Per
  això `partials/taxo-term-map.html` construeix un mapa de pàgines de terme
  equivalents a partir dels membres que comparteixen (clau = adreces catalanes
  dels músics ordenades). Les bandes, sales i entitats no es tradueixen i
  funcionen amb el mecanisme normal.
- L'idioma dels `hreflang` surt de `locale` (a `hugo.toml`), que és el mateix
  valor que fa servir el sitemap.
- **Col·lisions del mapa d'instruments**: la clau és el conjunt de membres, així
  que dues pàgines de terme amb els mateixos músics cauen a la mateixa entrada
  (passa amb «maraques» i «ukelele», que només tenen Alan Bike). `alternates.html`
  només accepta l'entrada del mapa si la versió del propi idioma és la pàgina que
  s'està renderitzant; si no, es queda amb els enllaços normals d'Hugo. Resultat:
  «ukelele» enllaça amb les seves traduccions i «maraques» (i «maracas» en ES/EN)
  queden amb `hreflang` propi i `x-default`, sense enllaços creuats equivocats.

### Sitemaps

- El sitemap **no** és el d'Hugo per defecte: hi ha
  `themes/40anys/layouts/_default/sitemap.xml`, amb tres diferències:
  - fa servir `partials/alternates.html`, de manera que el sitemap i l'HTML
    diuen exactament el mateix (abans les pàgines de terme d'instruments anaven
    sense `hreflang` o amb l'idioma en format `es` en lloc de `es-ES`);
  - hi afegeix `x-default` cap al català;
  - deixa fora les pàgines amb `robots=noindex` (`/cerca/` i `/stats/` en els
    tres idiomes), llistades a `params.sitemap_exclos` de `hugo.toml`.
- `<lastmod>`: surt a **totes** les pàgines amb la data de l'últim commit que va
  tocar el fitxer font. Surt de `enableGitInfo = true` (a `hugo.toml`), i per això
  el CI fa el checkout amb `fetch-depth: 0`: amb un clon superficial totes les
  pàgines agafarien la mateixa data i el `lastmod` seria mentida. Conseqüència
  pràctica: qualsevol canvi de contingut, en fer commit, actualitza el `lastmod`
  del sitemap sense tocar res més.
- **Se sotmeten els tres mapes per idioma**, no l'índex: a Search Console
  s'envien `/ca/sitemap.xml`, `/es/sitemap.xml` i `/en/sitemap.xml` (323 URL
  cadascun) i `static/robots.txt` els declara. El 4 de desembre de 2026 els tres
  van passar a estat «Correcta» amb 323 pàgines descobertes cadascun.
- **No s'ha de reintroduir un mapa únic a `/sitemap.xml`.** Entre l'1 i el 4 de
  desembre hi va haver `layouts/_default/sitemapindex.xml`, que generava un sol
  `<urlset>` amb les 969 URL. Es va fer perquè Search Console marcava
  `/sitemap.xml` com a «No s'ha pogut recollir», però l'1 de desembre el fitxer
  era encara l'índex de 496 B i el 4 de desembre, amb el `<urlset>` de 540 KB, la
  fila continuava fallant mentre que les tres URL noves es llegien a la primera.
  La conclusió és que l'estat estava enganxat a aquella URL concreta de Search
  Console, no al fitxer. S'ha eliminat la plantilla i `/sitemap.xml` torna a ser
  l'índex estàndard d'Hugo.

### Schema.org

| Pàgina | Tipus |
|---|---|
| Portada | `WebSite` (amb `creator` = Joan Linux i `SearchAction`) + `Organization` |
| Fitxa de músic | `Person` amb `ImageObject` (autoria i data de sessió), instruments, formacions i lloc de naixement |
| Fitxa de grup | `MusicGroup` amb els membres enllaçats |
| Instrument, llistes de secció | `CollectionPage` + `ItemList` |
| `/historia/` i `/fotografia/` | `Article` amb autor i `about` |
| Fitxa d'autor | `Person` amb `alternateName`, `jobTitle` i `sameAs` |
| Bibliografia | `Book` |
| Totes (menys la portada) | `BreadcrumbList` |

El codi viu a `partials/schema-global.html` (portada),
`partials/schema-page.html` (per tipus), `musics/single.html` i
`page/projecte.html` (els llibres). El lloc de naixement surt de
`born_city`: si porta parèntesis («Buenos Aires (Argentina)»), el país és el
del parèntesi; si no, Espanya.

### Fotografia de gran format

`content/{ca,es,en}/fotografia/` és una pàgina per idioma que explica el
procés (format mitjà 6×6 amb Hasselblad, gran format 8×10 amb Horseman,
pel·lícules, revelat amb Rodinal) i enllaça amb els músics, la història i el
projecte. Surt al peu de pàgina, a la portada, a l'índex del projecte i a la
fitxa de Joan Linux. Les dades tècniques (Hasselblad 500 C/M en 6×6, Horseman
en 8×10, Rollei RPX 100 / Ilford HP5 / Foma 100 i 400, revelador Rodinal) estan
confirmades per l'autor l'11 de novembre de 2026.

### Cercadors i assistents amb IA

- `static/robots.txt` permet els cercadors i els assistents que citen
  (GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot,
  PerplexityBot…) i bloqueja els d'ús exclusivament d'entrenament
  (Google-Extended, CCBot, Omgilibot).
- `/llms.txt` és el resum del lloc per a models de llenguatge: què és,
  pàgines principals, dades clau, autors, llibres i condicions de citació.
  **Es genera a la compilació** amb les xifres de `data/stats.yaml`
  (format de sortida `LLMS` a `hugo.toml`, plantilla
  `themes/40anys/layouts/index.llms.txt`); ja no és un fitxer escrit a mà. Si
  s'afegeix una secció nova al lloc, cal afegir-la a la llista de la plantilla.
  Només es genera en català.
- `scripts/seo-audit.py` revisa l'HTML generat: descripcions que cauen al text
  general, canonical, hreflang, títols repetits i validesa del JSON-LD.

### Decisions preses

- **Grups d'un sol membre** (423 de les 529 formacions): **noindex, follow** i
  fora del sitemap. Decisió del 29 de novembre de 2026, que substitueix la de
  l'11 de novembre (aleshores es mantenien indexats). Motiu: Search Console
  reportava 798 pàgines «rastrejades i no indexades» i aquestes fitxes, que
  repeteixen la del músic, són quasi el 57% de les URL del lloc. La lògica viu a
  `partials/noindex.html` i la fan servir la capçalera i el sitemap, perquè
  tots dos diguin el mateix.
- **Títols repetits** entre una fitxa de grup i la del músic amb el mateix nom
  («Tota Blues», «Alan Bike»…): són entitats distintes i es deixen així.
- **«Los Tres Cerditos»**: la fitxa d'Alan Bike deia «Los tres cerditos» i la de
  MA Lonesome «Los Tres Cerditos». S'ha unificat a la forma amb majúscules al
  web (tres idiomes) i `data/stats.yaml` ha passat de 531 a 530 formacions.
  **Pendent a la font**: cal fer el mateix canvi a `_fitxes/alan-bike.md` del
  repo privat; si no, la propera regeneració de `content/ca/musics/` el
  reintrodueix.

### Auditoria del 17 de desembre de 2026

L'informe complet és a `docs/auditoria-seo-geo-2026-12-17.md`. El diagnòstic:
el web està tècnicament bé però **no surt als cercadors** (cap fitxa de músic
indexada, 640 pàgines vistes des del setembre, gairebé cap enllaç entrant). Les
correccions fetes aquell dia:

- **Descripcions de les fitxes de músic**: ja no són el resum de la bio tallat a
  mitja frase. `seo-desc.html` les construeix amb el frontmatter (nom,
  instruments, ciutat i formacions, amb la cua de l'arxiu). Les formacions
  només s'hi posen si cap sencera dins dels 158 caràcters.
- **Portada**: el «músic destacat» surt també a l'HTML del servidor (abans el
  text i l'enllaç els posava el JavaScript i no hi havia cap camí de rastreig), i
  hi ha una secció nova `home-musics` amb vuit fitxes i enllaços a tots els
  índexs (grups, instruments, autors, bibliografia…). El `<main>` de la portada
  passa de 9 a 25 enllaços interns.
- **`/llms.txt` generat**: ja no és un fitxer escrit a mà; surt a la compilació
  amb les xifres de `data/stats.yaml` (format de sortida `LLMS` a `hugo.toml`,
  plantilla `themes/40anys/layouts/index.llms.txt`). Així no queda desfasat.
  Només es genera en català.
- **`static/stats-data.json`**: `fetch-stats.py` el poda abans de desar-lo
  (deixa el camí i el total de cada dia amb visites). Passa de 36 MB a uns
  65 KB. `robots.txt` el bloqueja, juntament amb `/index.json`.
- **`og:image` en JPEG**: la imatge de compartició era WebP i Meta
  (Facebook, Instagram, WhatsApp) no el garanteix.
- **Dates als `Article`**: `datePublished` i `dateModified` a `/historia/` i
  `/fotografia/`, a partir de l'historial de git.
- **`/visites/`** (el llibre de visites, 52 paraules) passa a `noindex, follow`
  des de `params.sitemap_exclos`.

Pendent, i és el que mourà les visites: **enllaços entrants** (els 148 músics, la
Societat de Blues, les sales, el Festival) i mirar **Search Console** en lloc de
`/stats`, que només compta el trànsit amb JavaScript.



---

## Stack tècnic

- **Hugo** v0.159+ · tema propi `40anys` (a `themes/40anys/`)
- **Idiomes actius:** Català (CA, per defecte, a l'arrel), Castellà (/es/) i Anglès (/en/)
- **Password gate:** desactivat (`password_protected = false`); el mecanisme (JS + localStorage) continua disponible
- **Portada / panell del llibre:** `partials/llibre-popup.html`, programat per dates (vegeu "Portada del llibre")
- **Analytics:** GoatCounter actiu (`params.goatcounter = '40anysbluesbcn'`)
- **CI/CD:** GitHub Actions → deploy a `40anysblues.112books.eu`

---

## Configuració Hugo (`hugo.toml`)

```toml
baseURL = 'https://40anysblues.112books.eu/'
theme = '40anys'
defaultContentLanguage = 'ca'
defaultContentLanguageInSubdir = false   # CA a l'arrel, sense prefix /ca/

[languages.ca]
  contentDir = 'content/ca'             # CRÍTIC: sense això les URLs van a /ca/*
  weight = 1
[languages.es]
  contentDir = 'content/es'
  weight = 2
[languages.en]
  contentDir = 'content/en'
  weight = 3

[taxonomies]
  instrument = 'instruments'   # → /instruments/{slug}/
  banda = 'bands'              # → /bands/{slug}/

[params]
  password_protected = false
  goatcounter = '40anysbluesbcn'
  telegram = 'https://t.me/blues40anysbcn'
  telegram_name = '40 anys de blues a Barcelona'
  author = 'Joan Linux'

# Dates i textos de la presentació i de la venda del llibre (font única)
[params.esdeveniment]
  inici = '2026-11-06T19:00:00+01:00'       # presentació
  obertura = '2026-11-06T18:00:00+01:00'    # una hora abans: el web s'obre sol
  lloc = 'Centre Cultural Collblanc La Torrassa'
  # ...

[params.venda]
  preu = '38'
  preu_soci = '33'
  email = 'info@societatbluesbarcelona.org'
  reserva_fins = '2026-11-04T23:59:59+01:00'
  reserva_fins_text = 'dimecres 4 de novembre'
```

---

## Estructura de directoris

```
40anysblues-web/
├── hugo.toml
├── content/ca/
│   ├── _index.md                        # homepage data
│   ├── musics/                          # GENERAT per Python — no editar
│   │   ├── _index.md                    # intro editorial (sí editable)
│   │   └── {id}/index.md               # fitxa de músic (NO editar, regenerar)
│   ├── historia/_index.md               # text Manuel López Poy
│   ├── sales/_index.md + {sala}/        # temples del blues
│   ├── entitats/_index.md + {entitat}/  # qui dona suport
│   ├── autors/{autor}/                  # fitxes d'autors
│   ├── projecte/index.md               # El Projecte (layout especial)
│   ├── cerca/                           # cerca full-text
│   ├── butlleti/, contacte/             # pàgines de servei
│   └── legal/                           # avís legal, cookies, privacitat
├── data/
│   └── stats.yaml                       # GENERAT per Python
├── static/
│   ├── autors/                          # fotos Joan Linux, Manolo Poy
│   ├── llibres/                         # portades
│   └── logotips/                        # logos del projecte + entitats
└── themes/40anys/
    ├── layouts/
    │   ├── _default/baseof.html         # base: favicon, fonts, header, footer, panell del llibre
    │   ├── musics/list.html             # llistat amb filtres JS
    │   ├── musics/single.html           # fitxa músic (born/death, instruments, bandes)
    │   ├── page/projecte.html           # stats, llibres, autors, logos, cita Dixon
    │   ├── partials/header.html         # logo + nav + cerca
    │   ├── partials/footer.html         # legal + xarxes socials
    │   ├── partials/og.html             # Open Graph / Twitter Card
    │   ├── partials/llibre-popup.html   # porta + panell del llibre (dates a hugo.toml)
    │   └── partials/scroll-utils.html  # progress bar + back-to-top
    └── static/css/main.css
```

---

## Convencions de contingut

### Idioma i estil
- **Només català.** No fem servir el castellà en cap comunicació, text ni document del projecte. Si algú no ho entén, que ho demani.
- **Sense emoticones.** No fem servir emojis ni emoticones enlloc (web, correus, xarxes socials, documentació).


### index.md vs _index.md
- **`_index.md`** → secció amb sub-pàgines (musics/, sales/, historia/)
- **`index.md`** → pàgina individual (musics/{id}/index.md, projecte/index.md)

### Fitxes de músic — frontmatter estàndard
```yaml
title: "Nom de Pantalla"      # malnom si en té, sinó nom complet
nom_complet: "Nom Complet"
malnom: "Alias"
born_year: 1965
born_city: "Barcelona"
death_year: 2020              # opcional, si escau
instruments: ["Guitarra", "Veu"]
bands: ["Nom Banda 1", "Nom Banda 2"]
ordre: 42
draft: false
session_date: "15/03/2021"
```

### Capitalització Catalan
Títols i menús: primera paraula + noms propis en majúscula, resta minúscula.
- ✓ "Els temples del blues"
- ✗ "Els Temples Del Blues"

### Signatures d'autor
Sempre cursiva amb link a fitxa: `*[Manuel López Poy](/autors/manuel-lopez-poy/)*`

---

## Tasques pendents

### Alta prioritat
- [x] Revisió automàtica de les traduccions al castellà i a l'anglès: les 190 pàgines
  de cada idioma s'han comparat amb la catalana i s'han corregit els defectes
  detectats (concordances, calcs, noms propis, cometes, països del `born_city`).
- [ ] Repàs humà final de les traduccions: llegir les pàgines canviades. Les
  decisions editorials ja estan preses (vegeu «Decisions de traducció»).
  El 2026-11-09 s'hi va fer una passada completa de control (catalanismes,
  barreges d'idioma, estructura, frontmatter i enllaços) sense cap avís pendent;
  només falta la lectura humana final.
- [x] Sincronitzar les traduccions quan es regenerin les fitxes: `scripts/check-i18n.py`
  i `scripts/check-stats.py` comproven la coherència i s'executen al CI abans de
  compilar, de manera que un desajust atura el desplegament.
- [x] Corregir a `_fitxes/` (repo privat) els casos normalitzats només al web:
  `pol-prats.md` («Saxo Tenor» → «Saxo tenor»), `dani-roto.md` (espai no
  separable dins de «SickRoto Blues BigBand Orquesta») i els cinc enllaços
  trencats de `ster-wax.md`, `frank-barnes.md`, `arnau-demons.md`,
  `txus-blues.md` i `cristian-moya.md`. Fet el 2026-11-09 (commits `1a886560`
  i `9a5d3ff2` del repo privat); el web ja coincidia.
- [x] Enllaços interns: `scripts/check-links.py` valida els enllaços del web generat
  al CI, i s'ha corregit la llista de bandes, que enllaçava amb espais
  (`/bands/the%20suitcase%20brothers/` en lloc de `/bands/the-suitcase-brothers/`).
- [x] Estadístiques: la pàgina `/stats` ja és multilingüe (dies de la setmana, textos
  dels gràfics, format de números per idioma) i calcula el període en hora local.
- [ ] **Visibilitat del web (auditoria del 2026-12-17).** El web està bé però
  no surt als cercadors: cap fitxa de músic indexada i gairebé cap enllaç
  entrant. Per ordre d'impacte:
  - [ ] **Enllaços entrants**: demanar-los als 148 músics, a la Societat de
    Blues de Barcelona, a les sales i al Festival de Blues. És el que mourà les
    visites; la resta és secundari.
  - [ ] **Mirar Search Console** (impressions i clics per consulta i pàgina) en
    lloc de `/stats`: GoatCounter només compta el trànsit amb JavaScript.
  - [ ] **Decidir què es fa amb les 422 formacions en noindex** (1266 URL, el
    56% del web). Per recuperar-les caldria donar-los contingut propi.
  - [ ] `sameAs` i `ProfilePage` a les fitxes de músic: demana un camp nou a
    `_fitxes/` i al generador (la Viquipèdia o Wikidata de cada músic).
- [ ] Brevo DNS: traduir templates al català
- [x] Obertura del web el 6/11: avançada de les 18:00 a les 08:00 perquè aquell dia no hi havia ningú amb ordinador. Verificat que la porta no surt i que el panell es plega als 5 segons; a les 18:00 el contingut passa sol al mode «avui».
- [ ] Confirmar el recompte final de músics: 148 documentats (fitxes = pàgines). Si el llibre imprès en té més, calen les fitxes que falten

### Contingut
- [ ] Fotografies dels músics → `content/ca/musics/{id}/`
- [x] Traducció del contingut al castellà i a l'anglès (esborrany complet, pendent de revisió)
- [x] Schema markup: Organization (`partials/schema-global.html`) i Person amb
  lloc i data de naixement, instruments i formacions (`musics/single.html`)

### Funcionalitats
- [x] Tooltip Wikipedia per a músics externs referenciats a les bios
  (`partials/wiki-tooltip.html`)
- [x] WebP + srcset per a imatges (parcial partials/img.html, variants 400/800/1400 px)

### Idees a estudiar

- [ ] **Còpies en paper dels retrats.** Estudiar com oferir còpies d'autor de les
  fotografies dels músics: mides i tiratge, còpia química al laboratori o impressió
  digital fine-art, signatura i certificat, emmarcat opcional, preu i enviament. Cal
  decidir el canal (encàrrec per correu com el llibre, botiga de 112 Books o un apartat
  nou al web) i si la fitxa de cada músic porta un enllaç «còpia en paper».
  **Blocatge legal previ:** les cessions actuals són per al llibre i el web; vendre
  còpies necessita un permís específic de cada músic (o dels hereus). Revisar els drets
  d'imatge de les fitxes abans de publicar preus.
- [ ] **Marxandatge.** Samarretes, bosses, postals o làmines amb els retrats i el
  logotip del projecte: catàleg mínim de dues o tres peces, proveïdor i tècnica,
  tirada curta de prova, preu i marge, cobrament a les presentacions o venda en línia.
  Depèn del mateix permís d'imatge que les còpies.
- Nota de treball amb el detall: `comunicacio/2026-11-18-idees-copies-marxandatge.md`
  (fora del repo web).

