# Tournoi de fléchettes

Page unique (`index.html`), déployée sur https://tournoi-flechettes-adriencantin35-5182.vercel.app/

- Joueurs individuels, photo optionnelle, max paramétrable (16 par défaut)
- Tirage cinématique : bulles prénom+photo dans un chapeau, doublettes révélées une par une, puis tirage des 2 poules
- Écran TV (`?ecran=CODE`) : cinématique + poules en live, prochain match affiché en gros
- Ordre des matchs préétabli, poules alternées, aucune équipe deux fois de suite si évitable
- Gagnants touchés depuis le téléphone de l'organisateur, synchro MQTT (broker.emqx.io, topic `tournoi-flechettes/<CODE>`, état retenu)
- QR code sur la TV après le tirage : chaque joueur scanne, choisit son équipe (`?equipe=CODE`) et la renomme
- Fin de poules : nombre de qualifiés par poule demandé, barrage automatique en cas d'ex æquo à la limite
- Persistance : localStorage côté organisateur + état MQTT retenu, reprise du tournoi en cours après bug/fermeture

## Révision par d'autres IA
Le code est volontairement en un seul fichier sans build. Toute modification doit préserver : la persistance, la synchro TV, l'ordre intelligent des matchs, le barrage d'ex æquo.
