#!/usr/bin/env python3
"""Construit ou reclasse le catalogue des épisodes de C'est pas sorcier.

Usage :
  python3 build_catalog.py              # reclasse catalog.json avec les règles actuelles
  python3 build_catalog.py --from-jsonl # reconstruit catalog.json depuis channel-videos.jsonl

Le classement par thème est une notation par mots-clés :
- mots-clés forts (« strong ») : sujet principal, poids 5 ;
- mots-clés faibles (« weak ») : terme ambigu, poids 1 ou 2 ;
- une expression de plusieurs mots est normalisée (« chauve-souris » -> « chauve souris »)
  et le pluriel final est toléré ;
- les égalités et les cas particuliers sont réglés par OVERRIDES (identifiant YouTube).
"""

import argparse
import collections
import json
import os
import re
import unicodedata

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATALOG_PATH = os.path.join(BASE_DIR, "catalog.json")
CHANNEL_PATH = os.path.join(BASE_DIR, "channel-videos.jsonl")

THEME_ORDER = [
    "Animaux & nature",
    "Corps humain & santé",
    "Espace & astronomie",
    "Terre, mers & climat",
    "Voyages & régions",
    "Physique & chimie",
    "Histoire & société",
    "Technologie & transports",
    "Alimentation",
    "Sport & loisirs",
    "Énergie & environnement",
    "Découvertes",
]

# Mots-clés forts (poids 5) et faibles (poids 2), séparés par des barres verticales.
# Les expressions multi-mots sont conservées telles quelles.
THEME_TERMS = {
    "Animaux & nature": {
        "strong": """
            animal | animaux | chien | chiens | chat | chats | cheval | chevaux | vache | vaches |
            cochon | cochons | mouton | moutons | poule | poules | oiseau | oiseaux | poisson | poissons |
            requin | requins | baleine | baleines | cétacé | cétacés | dauphin | dauphins | loup | ours |
            renard | cerf | sanglier | insecte | insectes | abeille | abeilles | fourmi | fourmis |
            papillon | papillons | mouche | mouches | moustique | moustiques | araignée | escargot | escargots |
            grenouille | serpent | serpents | lézard | tortue | tortues | crocodile | caïman | chauve-souris |
            singe | gorille | éléphant | lion | tigre | girafe | zèbre | kangourou | panda | loutre | castor |
            hérisson | écureuil | lapin | souris | taupe | chouette | hibou | aigle | aigles | faucon | pigeon |
            corbeau | manchot | pingouin | phoque | otarie | corail | récif | méduse | méduses | crabe | homard |
            huître | huîtres | moule | pieuvre | calmar | zoo | zoos | faune | espèce | espèces | biodiversité |
            forêt | forêts | arbre | arbres | plante | plantes | fleur | fleurs | champignon | champignons |
            graine | graines | pollen | ruche | nid | migration | hibernation | prédateur | prédateurs | proie |
            venin | domestiqué | domestication | sauvage | termites | cactus | mammouth | mammifères |
            transhumance | troupeau | élevage | pisciculture | ornithologique | phasme | phasmes |
            coquillage | coquillages | crustacés | algues | éponge | éponges | mouette | mouettes | goéland |
            goélands | volaille | pêche | pêcher | chasse | animaux sauvages | vie secrète | ver de terre |
            aquarium | aquariums | théorie de l'évolution
        """,
        "weak": """
            bois | miel | œuf | oeuf | œufs | oeufs | ferme | jungle | savane | mare | étang | aquarium |
            oiseaux de mer | vie animale
        """,
    },
    "Corps humain & santé": {
        "strong": """
            corps humain | cerveau | cerveaux | squelette | os | muscles | muscle | peau | yeux | oeil | œil |
            oreille | oreilles | nez | bouche | dent | dents | langue | main | mains | pied | pieds | jambe |
            jambes | bras | ventre | estomac | intestin | intestins | foie | rein | reins | poumon | poumons |
            respiration | digestion | circulation | nerf | nerfs | neurone | neurones | mémoire | sommeil | rêve |
            rêves | douleur | maladie | maladies | virus | bactérie | bactéries | microbe | microbes | vaccin |
            antibiotiques | cancer | diabète | alzheimer | allergie | allergies | fièvre | grippe | rhume |
            santé | médecin | médecins | hôpital | hôpitaux | chirurgie | anesthésie | sang | adn | gène | gènes |
            génétique | génétiques | hérédité | vieillissement | espérance de vie | naissance | bébé | grossesse |
            hormones | odorat | goût | toucher | vue | ouïe | équilibre | voix | rire | émotion | émotions |
            stress | peur | thérapie | thérapies | cellule | cellules | adolescence | épilepsie | épilepsies |
            cardiaque | sourd | sourds | aveugle | aveugles | sida | fécondation | pandémie | cannabis | tabac |
            clonage | prothèses | ostéopathie | acupuncture | nutrition | obésité | troubles dys | dys | jumeaux |
            jumeau | bipédie | greffe | greffes | organes | vitamine | calories | allergique | allergiques
        """,
        "weak": """
            corps | humain | hommes | femme | homme | vieillir | vieilli | âges de la vie | anatomie |
            psychologie | cerveaux
        """,
    },
    "Espace & astronomie": {
        "strong": """
            espace | planète | planètes | lune | soleil | étoile | étoiles | galaxie | univers | cosmos |
            astronaute | astronautes | cosmonaute | cosmonautes | fusée | fusées | satellite | satellites |
            station spatiale | mars | vénus | jupiter | saturne | mercure | comète | astéroïde | météore |
            éclipse | constellation | télescope | astronomie | gravité | apesanteur | impesanteur | orbite |
            système solaire | voie lactée | trou noir | année-lumière | apollo | ariane | spationaute |
            extraterrestres | big bang | sonde spatiale | conquête spatiale | espace
        """,
        "weak": """
            spatial | spatiale | lumière | étoiles filantes | ciel
        """,
    },
    "Terre, mers & climat": {
        "strong": """
            volcan | volcans | séisme | séismes | tremblement de terre | tsunami | montagne | montagnes |
            glacier | glaciers | neige | avalanche | avalanches | rivière | rivières | fleuve | fleuves |
            lac | lacs | océan | océans | mer | mers | marée | marées | vague | vagues | plage | plages |
            désert | déserts | sable | roche | roches | pierre | pierres | minéraux | minéral | cristal |
            cristaux | grotte | grottes | caverne | érosion | géologie | climat | météo | pluie | nuages |
            orage | tonnerre | éclair | éclairs | vent | vents | tempête | ouragan | ouragans | tornade |
            inondation | inondations | sécheresse | réchauffement | effet de serre | atmosphère | littoral |
            atlantique | pacifique | polaire | arctique | antarctique | banquise | iceberg | source | sources |
            nappe phréatique | foudre | souterraine | polders | tourbières | tourbière | risque sismique |
            recul des glaciers | mer morte | mers sous surveillance | haute montagne | géothermie? | mer |
            côtes | côte | rivage | volcanique | sismique | la loire
        """,
        "weak": """
            printemps | été | hiver | automne | saison | planète | nature | eau | terre | sol | sous-sol |
            littoral
        """,
    },
    "Voyages & régions": {
        "strong": """
            canaries | corse | nouvelle-calédonie | polynésie | pérou | sahara | auvergne | mercantour |
            venise | islande | atacama | cappadoce | pétra | petra | afrique | amazonie | guyane | zimbabwe |
            istanbul | europe | île d'ouessant | ouessant | marais poitevin | gorges de l'ardèche |
            mont-blanc | mont blanc | méditerranée | voyage | voyages | expédition | paradis | îles | île |
            tour du monde | régions | région | contrées | paysages magnifiques | cité | cités | andes |
            antilles | nouvelle calédonie | calédonie | route de la soie | gorges de l'ardèche |
            marais poitevin
        """,
        "weak": """
            france | français | françaises | ville | villes | village | désert | littoral | corse | pays
        """,
    },
    "Physique & chimie": {
        "strong": """
            physique | chimie | atome | atomes | molécule | molécules | électron | proton | neutron |
            électricité | électrique | magnétisme | aimant | aimants | lumière | laser | acoustique | sonore | onde |
            ondes | fréquence | pression | température | chaleur | froid | glace | vapeur | gaz | liquide |
            solide | matière | masse | poids | vitesse | accélération | chute | pendule | optique | lentille |
            miroir | prisme | couleur | couleurs | arc-en-ciel | pile | piles | batterie | batteries | circuit |
            radioactivité | nucléaire | nucléaires | radiation | rayon | rayons | ultraviolet | infrarouge |
            expérience | expériences | laboratoire | ballon | ballons | aérodynamique | caoutchouc | céramique |
            céramiques | action réaction | nanomonde | nanotechnologies | fer | aluminium | acier | combustion |
            foudre | aimants | pression | pneus | son en concert | le son | électricité moderne | force
        """,
        "weak": """
            air | eau | feu | feuille | métal | métaux | verre | plastique | pétrole | gaz | matière |
            couleur | couleurs | expériences scientifiques
        """,
    },
    "Histoire & société": {
        "strong": """
            histoire | guerre | guerres | soldat | soldats | débarquement | roi | rois | reine | château |
            châteaux | moyen âge | renaissance | révolution | empire | romain | romains | romaines | grecs |
            grèce | égypte | pharaon | pyramides | préhistoire | préhistorique | préhistoriques | dinosaure |
            dinosaures | fossile | fossiles | archéologie | archéologues | musée | museum | muséum | peinture |
            sculpture | sculpter | peindre | musique | festival | cinéma | théâtre | livre | livres | écriture | alphabet |
            langue | langues | religion | religions | islam | christianisme | judaïsme | bouddhisme | fête |
            fêtes | noël | carnaval | monnaie | argent | banque | banques | budget | économie | commerce |
            publicité | télévision | école | éducation | justice | prison | police | pompier | pompiers |
            élection | démocratie | agriculture | paysan | paysans | patrimoine | monument | aztèques | incas |
            inca | gaulois | calendrier | calendriers | louvre | grand palais | dette | banlieues | presse |
            journal | radio | concert | orgues | dessin animé | lettre | lettres | poste | hackers |
            information | templiers | opéra | versailles | cathédrales | bâtisseurs | château de versailles |
            christophe colomb | amérindiens | rome | villes romaines | antique | antiquité |
            traditions | loi | commandos | jeux de hasard | inventions | grandes inventions | sciences
        """,
        "weak": """
            france | français | françaises | gouvernement | état | société | politique | armée | militaire |
            militaire | pays | peuple | peuples | culture | art | arts | artiste | journaliste | télé |
            information | vidéo | film | films | photo | photographie | mode | vêtements
        """,
    },
    "Technologie & transports": {
        "strong": """
            train | trains | avion | avions | voiture | voitures | bateau | bateaux | navire | navires |
            sous-marin | sous-marins | vélo | vélos | moto | motos | camion | camions | bus | métro | tramway |
            hélicoptère | drone | drones | robot | robots | ordinateur | ordinateurs | informatique | numérique |
            programme | programmes | code | intelligence artificielle | algorithme | téléphone | téléphones |
            smartphone | smartphones | photo | photographie | caméra | vidéo | film | films | tournage |
            effets spéciaux | pont | ponts | tunnel | tunnels | barrage | barrages | éolienne | éoliennes |
            panneau solaire | usine | usines | machine | machines | moteur | moteurs | essence | diesel |
            pétrole | mine | mines | extraction | construction | bâtiment | bâtiments | maison | maisons |
            gratte-ciel | ascenseur | ascenseurs | internet | réseau | réseaux | application | applications |
            jeu vidéo | jeux vidéo | console | autoroute | autoroutes | hydravion | hydravions | dirigeable |
            dirigeables | voilier | électroménager | aéroport | aéroports | roissy | vêtement | vêtements |
            sécurité routière | tours | viaduc | ferroutage | tgv | port | ports | phare | phares | béton |
            pétrolier | gazoduc | oléoduc | satellites | fusée | navire-école | canadairs | aviation |
            forces aériennes | patrouille de france | locomotive | gare | circulation | conduire | roule |
            route | routes | roulage |
            roulent | voler | vole | plane | avion de défense | sous marins | sous-marin
        """,
        "weak": """
            technologie | technologies | transport | transports | industrie | industrielle | ingénieur |
            construction | maison | objets | invention | inventions | outil | outils | matériel | sécurité
        """,
    },
    "Alimentation": {
        "strong": """
            aliment | aliments | alimentation | nourriture | manger | cuisine | cuisinier | recette | recettes |
            pain | fromage | fromages | lait | produits laitiers | beurre | yaourt | chocolat | chocolats |
            sucre | bonbon | bonbons | gâteau | gâteaux | fruit | fruits | légume | légumes | viande | viandes |
            œuf | œufs | oeuf | oeufs | miel | café | thé | vin | bière | sel | épice | épices | saveur |
            saveurs | calorie | calories | vitamine | vitamines | protéine | protéines | graisse | graisses |
            fermentation | levure | boulangerie | pâtisserie | restaurant | restaurants | cantine | blé | farine |
            champagne | huile | olive | agrumes | caviar | faim | vanille | raisin | assiette | eaux minérales |
            sel de mer | huile d'olive | chocolats de paques | alimentaire | sel de la mer
        """,
        "weak": """
            goût | goûts | miam | boire | boisson | boissons | santé | pesticides | agriculture | ferme
        """,
    },
    "Sport & loisirs": {
        "strong": """
            sport | sports | football | rugby | tennis | natation | ski | skier | surf | skate | roller |
            escalade | randonnée | camping | pêche | chasse | jeu | jeux | jouet | jouets | parc d'attraction |
            attraction | manège | montagnes russes | cirque | magie | spectacle | spectacles | danse | danser |
            instrument | instruments | guitare | piano | violon | batterie | chant | chanter | parachute |
            parapente | épave | épaves | trésor | trésors | compétition | champion | champions | championnat |
            tournoi | olympique | j.o | roland garros | sélection | billard | sports d'hiver | station de ski |
            stations de ski | skier | patinage | athlétisme | basket | handball | cyclisme | course |
            courses | chevaux de course | jeux de hasard | jouer | joueurs | entraînement | rallye
        """,
        "weak": """
            loisirs | vacances | détente | musique | concert | festival | photographie | voile | vol |
            aventure | records | performance
        """,
    },
    "Énergie & environnement": {
        "strong": """
            énergie | énergies | renouvelable | renouvelables | solaire | éolien | hydraulique | géothermie |
            biomasse | hydrogène | pile à combustible | voiture électrique | voitures électriques | recyclage |
            tri | déchet | déchets | plastique | plastiques | verre | papier | carton | compost | pollution |
            pollutions | protection de la nature | parc national | réserve naturelle | espèce menacée |
            empreinte écologique | environnement | développement durable | charbon | déchets nucléaires |
            poubelle | pesticides | biocarburant | photovoltaïque | chimie verte | dérèglement climatique |
            énergies de la mer | économie d'énergie | consommation | centrale électrique
        """,
        "weak": """
            climat | réchauffement | pétrole | gaz | nucléaire | écologie | écologique | nature | planète |
            durable | propre | vert | verte
        """,
    },
    "Découvertes": {
        "strong": "",
        "weak": """
            découverte | découvertes | mystère | mystères | incroyable | secrets | science | sciences |
            expériences scientifiques | sorciers | dossier | spécial | émission | reportage
        """,
    },
}

# Corrections vérifiées à la main (identifiant YouTube -> thème).
OVERRIDES = {
    "0VX2elQ8YJE": "Technologie & transports",   # À la découverte des motos légendaires !
    "pB72hsu4QYg": "Technologie & transports",   # ASCENSEURS : Pourquoi l'être humain veut-il toujours monter plus haut ?
    "tIfXjPnPdu4": "Alimentation",               # Comment fabrique-t-on les chocolats de Pâques ?
    "9UOSQY6GXlI": "Technologie & transports",   # À pied, à mob, en voiture
}

# Corrections vérifiées à la main (titre -> thème), normalisées plus bas.
TITLE_OVERRIDES_RAW = {
    "Est-ce qu’on voit tous la même chose ?": "Corps humain & santé",
    "L’or c’est l’or !": "Terre, mers & climat",
    "Sorciers jouent sur mots": "Histoire & société",
    "Les mystères de notre planète...": "Terre, mers & climat",
    "L’agriculture bio peut nourrir et protéger la planète ?": "Énergie & environnement",
    "Comment l’électricité arrive dans nos maisons ?": "Technologie & transports",
    "Comment notre corps résiste face aux températures extrêmes !": "Corps humain & santé",
    "Comment retrouver son chemin sans GPS ?": "Technologie & transports",
    "Islande, terre de glace et de feu": "Voyages & régions",
    "Le froid abîme ton corps ?": "Corps humain & santé",
    "Les secrets explosifs de l'extraction de gaz !": "Énergie & environnement",
    "Que fait la police dans ses laboratoires ?": "Histoire & société",
    "Peindre comme un pro ! : Perspectives, couleurs et astuces": "Histoire & société",
    "Comment se déroule la rentrée dans les navires-école ?": "Technologie & transports",
    "Comment éviter les virus d'internet ?": "Technologie & transports",
    "Comment la science modifie les goûts de nos plats ?": "Alimentation",
    "Comment travailler sa voix pour chanter ?": "Sport & loisirs",
    "Des millions de dinosaures dorment sous nos pieds ?": "Histoire & société",
    "L’histoire incroyable de la naissance de la Corse !": "Voyages & régions",
    "Zimbabwe : Comment vaincre la faim dans le monde ?": "Alimentation",
    "Comment fonctionne la France ?": "Histoire & société",
    "D'où viennent les français": "Histoire & société",
    "L’origine des français ?": "Histoire & société",
    "Voyage au cœur de la matière": "Physique & chimie",
    "Voyage dans l'invisible": "Découvertes",
    "RALLYE DANS LE DESERT : Les sorciers roulent des mécaniques": "Sport & loisirs",
    "L’école peut se faire en mer ?": "Voyages & régions",
    "Du vent dans les voiles": "Technologie & transports",
    "De la vache au fromage : les mystères de la ferme enfin révélés !": "Alimentation",
    "PEROU : au cœur de l’empire Inca 52’": "Voyages & régions",
    "Le Sable est Dangereux pour nos pieds ?": "Terre, mers & climat",
    "Comment enregistrer seul son album de musique ?": "Histoire & société",
    "Comment enregistrer son album ?": "Histoire & société",
    "Les sorciers taillent la route": "Technologie & transports",
    "BETON : Les sorciers au pied du mur": "Technologie & transports",
    "Sorciers ne manquent pas d'air": "Physique & chimie",
}


def norm(s):
    s = (s or "").lower().replace("œ", "oe").replace("æ", "ae")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("'", " ").replace("’", " ").replace("-", " ")
    return re.sub(r"[^a-z0-9 ]", " ", s).strip()


def _compile_terms():
    compiled = []
    for theme in THEME_ORDER:
        terms = THEME_TERMS.get(theme, {})
        found = {}
        for level, weight in (("strong", 5), ("weak", 2)):
            raw = terms.get(level, "")
            for phrase in raw.split("|"):
                phrase = phrase.strip()
                if not phrase:
                    continue
                p = norm(phrase)
                if not p:
                    continue
                # Le '?' signale un terme placé en observation (poids faible).
                if phrase.endswith("?"):
                    w = 1
                    p = p.rstrip("? ").strip()
                else:
                    w = weight + (2 if " " in p else 0)
                found.setdefault(p, w)
        # Le motif tolère déjà le pluriel final : « mystere » couvre « mysteres ».
        # On supprime donc les doublons singulier/pluriel pour ne pas compter deux fois.
        for p in sorted(list(found), key=len):
            if p.endswith("s") and p[:-1] in found:
                found[p[:-1]] = max(found[p[:-1]], found[p])
                del found[p]
        pats = [(p, w, re.compile(r"\b" + re.escape(p) + r"s?\b")) for p, w in found.items()]
        compiled.append((theme, pats))
    return compiled


COMPILED = _compile_terms()


TITLE_OVERRIDES = {norm(k): v for k, v in TITLE_OVERRIDES_RAW.items()}


def classify(title, video_id=None):
    if video_id and video_id in OVERRIDES:
        return OVERRIDES[video_id]
    n = norm(title)
    if n in TITLE_OVERRIDES:
        return TITLE_OVERRIDES[n]
    scores = collections.OrderedDict((t, 0) for t in THEME_ORDER)
    for theme, pats in COMPILED:
        for phrase, weight, pat in pats:
            if pat.search(n):
                scores[theme] += weight
    best_theme, best_score = "Découvertes", 0
    for theme in THEME_ORDER:
        if scores[theme] > best_score:
            best_theme, best_score = theme, scores[theme]
    return best_theme


FR = re.compile(r"\b(le|la|les|des|du|de|dans|sur|aux|comment|pourquoi|quand|avec|pour|chez|sous|entre|est|sont|qui|que|quoi|un|une|et|au|en|par|pas|plus|tout|tous|nos|votre|notre)\b", re.I)
EN = re.compile(r"\b(how|what|why|when|where|the|does|do|is|are|of|in|on|and|to|with|from|your|our|can|will)\b", re.I)


def lang(t):
    t = re.sub(r"c'est pas sorcier|it's not rocket science|full episode|complete series", "", t, flags=re.I)
    fr, en = len(FR.findall(t)), len(EN.findall(t))
    return "fr" if fr > en else ("en" if en > fr else "?")


def clean_title(t):
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"^C'est [Pp]as [Ss]orcier\s*[-–|:]\s*", "", t)
    t = re.sub(r"\s*[-–|]\s*C'est [Pp]as [Ss]orcier.*$", "", t)
    t = re.sub(r"\s*\[.*\]\s*$", "", t).strip(" -–|")
    if t.isupper() and len(t) > 8:
        t = t.capitalize()
    return t


def reclassify(path=CATALOG_PATH, overrides=None):
    with open(path, encoding="utf-8") as f:
        eps = json.load(f)
    changed = 0
    for e in eps:
        theme = classify(e["title"], e.get("id"))
        if e.get("theme") != theme:
            e["theme"] = theme
            changed += 1
    return eps, changed


def build_from_jsonl(channel_path=CHANNEL_PATH):
    vids = []
    with open(channel_path, encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            vids.append({"id": d.get("id"), "title": d.get("title") or "", "dur": d.get("duration") or 0})
    seen = {}
    for v in vids:
        if v["dur"] < 1200 or lang(v["title"]) != "fr" or "rocket science" in v["title"].lower():
            continue
        title = clean_title(v["title"])
        key = norm(title)
        if not key:
            continue
        if key in seen and seen[key]["dur"] >= v["dur"]:
            continue
        seen[key] = {"id": v["id"], "title": title, "dur": v["dur"], "theme": classify(title, v["id"])}
    return sorted(seen.values(), key=lambda e: norm(e["title"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-jsonl", action="store_true", help="reconstruire depuis channel-videos.jsonl")
    parser.add_argument("--catalog", default=CATALOG_PATH)
    parser.add_argument("--jsonl", default=CHANNEL_PATH)
    args = parser.parse_args()

    if args.from_jsonl:
        eps = build_from_jsonl(args.jsonl)
        changed = len(eps)
        print("Catalogue reconstruit :", len(eps), "épisodes")
    else:
        eps, changed = reclassify(args.catalog)
        print("Épisodes reclassés :", changed)

    with open(args.catalog, "w", encoding="utf-8") as f:
        json.dump(eps, f, ensure_ascii=False)
        f.write("\n")

    counts = collections.Counter(e["theme"] for e in eps)
    print("Épisodes :", len(eps))
    for theme in THEME_ORDER:
        if counts.get(theme):
            print(f"  {counts[theme]:3d}  {theme}")


if __name__ == "__main__":
    main()
