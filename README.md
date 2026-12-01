# bd-bd.fr

Site de Bras Dessus, Bras Dessous (Christelle Boutonnet), publié sur Netlify depuis la branche `production`.

- `source/` : site d'origine (accueil, mentions légales, logos, images).
- `contenu/pages/` : pages thématiques (texte + en-tête de métadonnées).
- `contenu/articles/` : articles du journal (`/journal/`), un fichier par article.
- `build.py` : assemble le site final dans `site/` (charte, en-tête, pied, données structurées, sitemap).
- `site/` : ce qui est mis en ligne (dossier publié par Netlify).

Ajouter un article : créer `contenu/articles/<slug>.html`, puis
`python3 build.py source site contenu/pages contenu/articles`, puis committer et pousser sur `production`.
