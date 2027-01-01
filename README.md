# mosquito-site

Landing, support and legal website for **Mosquito Simulator: Bite & Run** (iPhone, App Store id 6827985347).
Static HTML built by one Python script (standard library only). No framework, no outside scripts, no cookies; two small own
scripts (slider and gallery buttons, browser game).

Live (Cloudflare Workers, `wrangler deploy` after `python3 build.py --out dist`): https://mosquitosim.com/

App Store Connect points at three URLs that must keep working: the **support URL** (site root, with a `#support`
section), `privacy.html` and `terms.html`. All three are generated at the same paths.

## Layout

```
site.config.json      ← the one place for base URL, contact email, App Store id, analytics slot, IndexNow key
build.py              ← builds the site
src/content/<lang>/   ← page sources: en (master), tr, de, es, pt-br, fr, ja. Front matter + HTML with [[placeholders]]
src/legal/            ← privacy.html, terms.html (English + Turkish summary; not translated on purpose)
src/assets/           ← site.css, self-hosted fonts (Cinzel, Barlow; SIL OFL), processed images
tools/images.py       ← turns picked in-game frames from ../mosquito-game into AVIF/WebP, OG card, favicons
tools/images_new.py   ← home page pictures of the new version (hero, rooms); sources are kept outside the repo
tools/images_film.py  ← the large pictures of the 2027 design and the gallery (sources outside the repo)
tools/check_translation.py  ← structure check of a translation against English
tools/verify.py       ← link / hreflang / JSON-LD / HTML checks against a running local server
tools/indexnow.py     ← tells IndexNow about the pages whose `modified` equals `site_updated` in the config
SEO-GEO-CHECKLIST.md  ← rulebook rule id → how the site satisfies it
```

Everything else at the top level (index.html, `tr/`, `assets/`, sitemap.xml, robots.txt, llms.txt …) is **generated**.
Do not edit it by hand; edit `src/` and rebuild. `.build-manifest.json` lists generated files so stale ones get removed.
`_config.yml` keeps `src/`, `tools/`, this README and the config out of the GitHub Pages output.

## Build and preview

```bash
python3 build.py                                   # writes the site into this folder (what GitHub Pages serves)

# local preview with the same sub-path as production
python3 build.py --out /tmp/msite/mosquito-site --base http://localhost:8765/mosquito-site/
(cd /tmp/msite && python3 -m http.server 8765)     # open http://localhost:8765/mosquito-site/
python3 tools/verify.py /tmp/msite/mosquito-site http://localhost:8765/mosquito-site/
```

Always run the plain `python3 build.py` last before committing, so the committed files carry the production base URL.

### Editing content

- English is the master. Each page file has front matter (`title` 30–60 chars, `description` ≤ 155, `h1`, `nav`,
  `published`, `modified`) and an HTML fragment. Change `modified` only when the content really changes.
- Placeholders: `[[url:species]]` localized link, `[[img:id|alt|caption]]`, `[[hero:…]]`, `[[slides]] … [[/slides]]` (one line `id|alt|name` each)
  (full-width home hero, uses `id` and `id-tall`), `[[species:id|alt]]`,
  `[[cta]]` App Store button, `[[email:Subject]]` contact link, `[[appstore]]`, `[[asset:img/file]]`.
- `[[scene key|classes|alt]] … [[/scene]]` full-screen picture with text on it. `[[show label]]` … `[[/show]]` gallery row, one line per
  insect: `key|alt|name|line|state`, state is `now` (in the game), `soon` (coming version) or `making` (still being made).
- Gallery: the three design pictures at the top carry "Design artwork". When studio pictures of the same strength exist,
  replace the pictures in `tools/images_film.py` and take the caption out of the seven `gallery.html` files.
- A new guide article: one file per language, then add its key to `PAGES`, `ARTICLES` and `HEAD_ART` in build.py and a card in `guide.html`.
- After changing English, update the other six languages and run `python3 tools/check_translation.py <lang>`.
  The translations are native-style copy but have not had a human native review yet: get one for ja and pt-br first.
- Images: edit the picks in `tools/images.py`, run `python3 tools/images.py`, rebuild. Only real in-game frames.

### App Store badge

Apple's official "Download on the App Store" badge could not be downloaded here, so the site uses a styled text
button (no Apple logo, nothing imitating Apple artwork). To switch to the official badge: download the localized
SVGs from https://developer.apple.com/app-store/marketing/guidelines/ (Marketing Resources → badges), save them as
`src/assets/img/badge-<lang>.svg`, and change `Site.cta()` in build.py to render `<img>` with the badge (min height
40 px, clear space ¼ of its height, unmodified).

## Contact email

`contact_email` in `site.config.json` is used on the home support section, `/support/`, privacy and terms only.
Switch it to a support alias (e.g. support@yourdomain) and rebuild. `press_email` is empty, so the press kit links to
the support page; set it to a press alias to show an address there.

## Analytics

None by default: no cookies, no consent banner needed (KVKK/GDPR). To add privacy-friendly analytics, paste the
snippet into `analytics_head_html` in `site.config.json` (e.g. Cloudflare Web Analytics beacon or Plausible) and
rebuild; `_headers` CSP must then allow that script's domain. Installs from the site show up in App Store Connect →
App Analytics → Sources → Web Referrer.

## Deploy

The site runs on Cloudflare Workers static assets (`wrangler.jsonc`), project `mosquito-site`.

```bash
python3 build.py --out dist && python3 build.py   # dist for the deploy, root for the repo
git commit && git push
npx wrangler deploy                               # prints the version id
python3 tools/indexnow.py                         # only after real content changes; set site_updated first
```

Going back: `npx wrangler rollback <version id>` (ids: `npx wrangler deployments list`).
The live branch is `growth/mosquito-2-site`. `app-ads.txt` may only contain the exact line(s) AdMob gives.

## Google ve Bing: bir kez yapılacaklar (Türkçe)

Bu adımlar hesap ister, o yüzden site tarafından yapılamaz. İki ayrı yer var, her biri bir kez yapılır.

### Google Search Console

1. https://search.google.com/search-console adresini aç, kendi Google hesabınla gir.
2. Sol üstteki listeden **Mülk ekle**'yi seç.
3. Soldaki **Alan adı** kutusuna `mosquitosim.com` yaz, **Devam**'a bas.
4. Google bir TXT kaydı gösterir (`google-site-verification=...`). **Kopyala**'ya bas.
5. Başka sekmede https://dash.cloudflare.com aç, `mosquitosim.com`'u seç, **DNS → Records → Add record**.
   Type: `TXT`, Name: `@`, Content: kopyaladığın satır. **Save**.
6. Search Console'a dön, **Doğrula**'ya bas. Olmazsa on beş dakika bekleyip yeniden dene. TXT kaydını sonra silme.
7. Sol menüde **Site haritaları** → kutuya `https://mosquitosim.com/sitemap.xml` yaz → **Gönder**.
   Site haritası resimleri de içerir, ayrıca resim haritası göndermek gerekmez.
8. Üstteki arama kutusuna sırayla şu adresleri yapıştır, her birinde **Dizine eklenmesini iste**'ye bas:
   - `https://mosquitosim.com/`
   - `https://mosquitosim.com/tr/`
   - `https://mosquitosim.com/gallery/`
   - `https://mosquitosim.com/tr/gallery/`
   - `https://mosquitosim.com/guide/why-mosquitoes-bite-some-people-more/`
   - `https://mosquitosim.com/tr/guide/why-mosquitoes-bite-some-people-more/`
9. Birkaç hafta sonra **Performans** sayfasına bak: **Sorgular** hangi kelimelerle bulunduğunu, arama türü **Resim**
   seçilince galerinin ne yaptığını gösterir.

### Bing Webmaster Tools

1. https://www.bing.com/webmasters aç, Google hesabınla gir.
2. **Import from Google Search Console** → **Import** → izin ver → `mosquitosim.com`'u seç → **Import**.
   Böylece ayrıca doğrulama gerekmez. (Önce yukarıdaki Google adımları bitmiş olmalı.)
3. Sol menüde **Sitemaps** → `https://mosquitosim.com/sitemap.xml` listede yoksa **Submit sitemap** ile ekle.
4. Sol menüde **IndexNow** sayfasında gönderilen adresler görünür; orada yapılacak bir şey yok.
5. Varsa **AI Performance** sayfası, Copilot cevaplarında sitenin kaç kez kaynak gösterildiğini söyler.

Menü adları zamanla değişebilir; aynı işi yapan en yakın adı seç.

## When Google Play is live

Until that day the site only says "Coming soon to Google Play" as plain text. On the day the app can really be downloaded:

1. **Button:** put the real address (`https://play.google.com/store/apps/details?id=...`) into `site.config.json` as
   `play_store_url` and change `Site.cta()` in `build.py`: the `play-soon` line becomes a second link. Open the address
   signed out first. This one part is used on every page that has the App Store button.
2. **Badge:** from then on Google's official "Get it on Google Play" badge may be used. Download it per language from the
   Google Play partner marketing site, keep it in `src/assets/img` (the CSP allows no outside pictures), follow its size and
   clear-space rules. Show it only together with an equal App Store button.
3. **Structured data:** in `game_node()` add Android to `operatingSystem` and `gamePlatform`, the Google Play address to
   `sameAs`, `installUrl` and the offer. Not one day earlier. Add `google-play-app` to the head only if wanted.
4. **Texts in seven languages:** `play_soon` in `ui.json`; Android row in `home.html` and `press.html`; the Android answer in
   `faq.html` (it stands in the first paragraph too) and `support.html`; App Store wording in the footer (`foot-note`);
   refund, cancel and restore answers need the Google Play way as well; sentences that say "iPhone game" (definition
   sentence, titles, descriptions).
5. **llms.txt:** the platform line in `text_files()`.
6. **Privacy and terms:** read the Android parts again and compare them with the version that is live.
7. Set `modified` and `site_updated`, run the checks, deploy, `python3 tools/indexnow.py`.

## Checks worth doing after a large change

- https://search.google.com/test/rich-results and https://validator.schema.org on home, gallery, FAQ and one article.
- PageSpeed Insights on home (mobile) and one article.
- Ask ChatGPT, Gemini, Perplexity and Claude "What is Mosquito Simulator: Bite & Run?" and note date, model and answer
  (rulebook OLC-04/05, ENT-10, BOT-06).
- Wikidata item for the game, then add it to `developer_same_as`.

## Ideas for the next guide articles (one per 3 days at first, rulebook MIM-10)

"Why do mosquitoes buzz in your ear?", "How long do mosquitoes live?",
"Mosquito vs gnat vs midge", "How the Asian tiger mosquito spread", "Night 13 (Exam Hall) walkthrough". Each must add
something the top results lack (game data, sourced numbers) and link back to species/how-to-play.
