# C'est pas sorcier — catalogue vidéo

Site live : https://cest-pas-sorcier-adriencantin35-5182.vercel.app/

464 épisodes complets FR de la chaîne officielle YouTube, classés par thème, lecture intégrée (embed youtube-nocookie), recherche texte + vocale (Web Speech fr-FR), diffusion Chromecast (Google Cast).

Page statique autonome, sans backend ni compte. Tout est en français.

## Fichiers

- `index.html` : page déployée (autonome, catalogue embarqué) — générée par `build_page.py`
- `catalog.json` : 464 épisodes (id YouTube, titre, thème, durée)
- `build_catalog.py` : construit le catalogue depuis la chaîne (`--from-jsonl`) ou reclasse `catalog.json` (par défaut)
- `build_page.py` : génère `index.html` depuis `catalog.json`
- `cast/receiver.html` : récepteur Cast (page web lancée sur la Chromecast)

## Refonte réalisée

### Interface mobile d'abord
- Header collant compact : **111 px** de haut sur mobile (au lieu d'environ 320 px), avec titre, Cast, hasard, plein écran et recherche + micro.
- Thèmes dans **une seule rangée horizontale défilante** (12 thèmes), au lieu de 11 puces empilées.
- **Première vidéo à 190 px** du haut sur mobile (390×844) : 6 cartes visibles sur le premier écran.
- Cartes en liste horizontale sur mobile (vignette 132 px + titre lisible), grille en colonnes dès 640 px.
- Zone de statut vocal placée sous le header (elle ne reste pas collée en haut).

### Thèmes corrigés (`build_catalog.py`)
- Nouveau classement par mots-clés forts/faibles, avec suppression des doubles comptes singulier/pluriel et normalisation des ligatures (`œ`).
- Vérifié à la main : `OVERRIDES` (id YouTube) et `TITLE_OVERRIDES_RAW` (titres) corrigent les cas limites.
- Épisodes cités corrigés : « À la découverte des motos légendaires ! », « ASCENSEURS… », « À pied, à mob, en voiture » → **Technologie & transports** ; « Comment fabrique-t-on les chocolats de Pâques ? » → **Alimentation**.
- « Terre, mers & climat » passe de **122 à 43 épisodes**. Création du thème **Voyages & régions** (32 épisodes : Corse, Canaries, Venise, Pérou, Sahara, Auvergne…). « Découvertes » n'a plus que 3 épisodes résiduels.
- Répartition finale (464) : Animaux & nature 83, Corps humain & santé 54, Espace & astronomie 15, Terre, mers & climat 43, Voyages & régions 32, Physique & chimie 31, Histoire & société 72, Technologie & transports 69, Alimentation 29, Sport & loisirs 20, Énergie & environnement 13, Découvertes 3.

### Performance
- Rendu par lots de **24 cartes** au lieu des 464 d'un coup ; chargement automatique au défilement (IntersectionObserver) + bouton « Charger plus d'épisodes ».
- Vignettes adaptées : `mqdefault.jpg` (320×180) par défaut, `srcset` avec `hqdefault.jpg` en 480w, `loading="lazy"`, `decoding="async"`.
- Catalogue toujours embarqué dans la page, aucune dépendance de build à l'exécution.

### Recherche texte et vocale
- Conservées à l'identique (normalisation accents, mots ignorés, classement vocal, 5 suggestions).
- En cas de diffusion Cast active, la commande vocale envoie l'épisode sur la TV.

## Chromecast : ce qui marche, ce qui dépend de Google

Le code est prêt et testé jusqu'à la demande de connexion : SDK Cast chargé, bouton Cast, envoi de l'épisode choisi ou de la vidéo en cours au récepteur, gestion connexion/déconnexion, repli propre sans appareil ou sans identifiant.

**Ce qui ne peut pas marcher sans une action côté Google Cast :**
- L'identifiant du récepteur (`CAST_APP_ID`). Une page web ne peut pas diffuser un embed YouTube sur le récepteur par défaut de Google (Media Receiver) : il faut un **Custom Receiver** enregistré, qui charge `cast/receiver.html` (lecteur YouTube IFrame API) sur la Chromecast.
- **Aucune clé API Google Cloud n'est nécessaire** : c'est un **identifiant d'application Cast** (8 caractères) qui sert de clé.
- Le domaine du récepteur doit être en **HTTPS** pour être publié (Vercel l'est ; `localhost` n'est pas accepté comme URL de récepteur). La page émettrice doit aussi être en HTTPS (indispensable pour l'API Presentation utilisée par Cast).
- Tant que le récepteur n'est pas **publié**, seuls les appareils Cast enregistrés comme « test devices » dans la console le voient. Après publication, toutes les Chromecast y accèdent.
- Le **Web Sender SDK** fonctionne sur **Chrome ordinateur et Chrome Android** (HTTPS). Il ne fonctionne pas sur **iPhone/iPad (Safari ou Chrome iOS)** ni sur Firefox : dans ce cas, le bouton Cast propose automatiquement **« Ouvrir dans YouTube »**, où le bouton Cast natif de YouTube prend le relais. C'est aussi le repli quand aucun appareil n'est trouvé ou tant que `CAST_APP_ID` n'est pas configuré.

### Ce qu'Adrien doit faire dans la console Cast (une seule fois)
1. Créer un compte développeur Google Cast sur https://cast.google.com/publish (**5 $ US une fois**, non remboursable).
2. **Applications → Add New Application → Custom Receiver**.
   - Nom : `C'est pas sorcier`
   - Receiver Application URL : `https://cest-pas-sorcier-adriencantin35-5182.vercel.app/cast/receiver.html` (adapter si la racine du projet Vercel n'est pas `cest-pas-sorcier/`).
   - Enregistrer, puis copier l'**Application ID**.
3. **Devices → Add New Device** : saisir le numéro de série de la Chromecast (visible en castant la page de la console sur la TV), attendre ~15 min, puis débrancher/rebrancher la Chromecast.
4. Tester sur le domaine déployé (HTTPS) avec Chrome ordinateur ou Android, sur le même Wi-Fi que la Chromecast.
5. Quand c'est validé, **Publish** le récepteur dans la console pour que tout le monde l'utilise (renseigner les infos de « Sender Details → Web » demandées : URL du site).
6. Donner l'Application ID (ou le mettre dans un secret Vercel / variable d'environnement) puis reconstruire la page :

```bash
CAST_APP_ID=XXXXXXXX python3 build_page.py
```

Sans `CAST_APP_ID`, la page reste fonctionnelle : le bouton Cast affiche un message clair et propose « Ouvrir dans YouTube ».

## Commandes

```bash
cd cest-pas-sorcier
python3 build_catalog.py                          # reclasse catalog.json avec les règles actuelles
python3 build_catalog.py --from-jsonl             # reconstruit depuis channel-videos.jsonl (si présent)
CAST_APP_ID=XXXXXXXX python3 build_page.py        # régénère index.html
python3 -m http.server 3000                       # prévisualisation locale (le Cast exige HTTPS, tester sur Vercel)
```

## Déploiement

- Ne pas déployer en production sans validation d'Adrien.
- Pousser la branche dédiée et ouvrir une PR sur `AdrienC35/portfolio` : Vercel crée une URL de prévisualisation par PR, c'est l'endroit idéal pour tester sur mobile et renseigner l'URL du récepteur dans la console Cast.
- Chaque fusion sur `main` (une fois validée) déclenche le déploiement de production Vercel.
