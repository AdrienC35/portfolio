# C'est pas sorcier — catalogue vidéo

Site live : https://cest-pas-sorcier-adriencantin35-5182.vercel.app/
464 épisodes complets FR de la chaîne officielle YouTube, classés par thème, lecture intégrée (embed youtube-nocookie), recherche texte + vocale (Web Speech fr-FR).

## Fichiers
- `index.html` : page déployée (autonome, catalogue embarqué)
- `catalog.json` : 464 épisodes (id YouTube, titre, thème, durée)
- `build_catalog.py` : construit le catalogue depuis la chaîne
- `build_page.py` : génère index.html depuis catalog.json

## Révision par d'autres IA (Mistral Vibe, etc.)
Adrien trouve le site nul en l'état. À réviser : design/UX mobile, qualité de la classification par thème, recherche vocale, performance, cast TV.
Contraintes : rester une page statique déployable sur Vercel, lecture via embed YouTube (rien hébergé), français.
