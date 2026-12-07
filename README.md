# LAIP website — laip-science.org

Strona labu zbudowana w [Hugo](https://gohugo.io), hostowana na GitHub Pages.
Każdy `git push` na gałąź `main` automatycznie buduje i publikuje stronę (`.github/workflows/deploy.yml`).

## Pierwsze uruchomienie

1. Utwórz repo na GitHubie (np. `kgraczyk/laip` albo nowe `laip-website`) i wypchnij te pliki:
   ```bash
   git init -b main
   git add .
   git commit -m "LAIP website"
   git remote add origin git@github.com:kgraczyk/laip-website.git
   git push -u origin main
   ```
2. W repo: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. Zakładka **Actions**: po 1–2 min strona działa pod `https://kgraczyk.github.io/<repo>/`.

## Podpięcie domeny laip-science.org (Cloudflare)

1. Cloudflare → domena → **DNS → Records**, dodaj:
   | Typ   | Nazwa | Wartość               | Proxy        |
   |-------|-------|-----------------------|--------------|
   | A     | @     | 185.199.108.153       | DNS only (szara chmurka) |
   | A     | @     | 185.199.109.153       | DNS only |
   | A     | @     | 185.199.110.153       | DNS only |
   | A     | @     | 185.199.111.153       | DNS only |
   | CNAME | www   | kgraczyk.github.io    | DNS only |
   Ważne: **wyłącz proxy (pomarańczową chmurkę)**, inaczej GitHub nie wystawi certyfikatu HTTPS.
2. GitHub → repo → **Settings → Pages → Custom domain**: `laip-science.org` → Save.
   Gdy weryfikacja przejdzie, zaznacz **Enforce HTTPS**.
3. (Zalecane) GitHub → Twoje konto → **Settings → Pages → Add a domain** — weryfikacja domeny.

## Edycja treści

| Co                         | Gdzie |
|----------------------------|-------|
| Nazwa labu, linki, e-mail  | `hugo.toml` (sekcja `[params]`) |
| Strona główna — wstęp      | `content/_index.md` |
| Obszary badań (kafelki)    | `data/research.yaml` |
| O labie                    | `content/lab.md` |
| Zespół                     | `data/team.yaml` (zdjęcia do `static/images/team/`) |
| O mnie                     | `content/about.md` (zdjęcie do `static/images/`) |
| Kontakt                    | `content/contact.md` |
| Publikacje                 | `publications.bib` — lista generuje się sama |
| Blog                       | `content/blog/` — nowy plik `.md` = nowy wpis |

Miejsca do uzupełnienia są oznaczone `TODO` (`grep -rn TODO .`).

### Publikacje
Wklej nowy wpis BibTeX (np. z INSPIRE) do `publications.bib`. Dodatkowe pola:
`featured = {true}` (pokaż na stronie głównej), `code = {url}`, `slides = {url}`.

### Nowy wpis na blogu
Skopiuj `content/blog/2026-12-welcome.md`, zmień nazwę pliku, `title` i `date`.
`math: true` włącza wzory LaTeX (`$...$`, `$$...$$`). Można edytować nawet w przeglądarce na GitHubie (ikona ✏️).

## Podgląd lokalny

```bash
python3 tools/bib2json.py          # odśwież listę publikacji
hugo server                        # http://localhost:1313
```
Wymaga Hugo extended ≥ 0.128 (`brew install hugo` / `sudo snap install hugo`).
