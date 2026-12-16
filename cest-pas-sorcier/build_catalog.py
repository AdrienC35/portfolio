import json, re, unicodedata, collections

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("'", " ").replace("’", " ")
    return re.sub(r"[^a-z0-9 ]", " ", s)

FR = re.compile(r"\b(le|la|les|des|du|de|dans|sur|aux|comment|pourquoi|quand|avec|pour|chez|sous|entre|est|sont|qui|que|quoi|un|une|et|au|en|par|pas|plus|tout|tous|nos|votre|notre)\b", re.I)
EN = re.compile(r"\b(how|what|why|when|where|the|does|do|is|are|of|in|on|and|to|with|from|your|our|can|will)\b", re.I)

def lang(t):
    t = re.sub(r"c'est pas sorcier|it's not rocket science|full episode|complete series", "", t, flags=re.I)
    fr, en = len(FR.findall(t)), len(EN.findall(t))
    return "fr" if fr > en else ("en" if en > fr else "?")

THEMES = [
    ("Animaux & nature", "animal animaux chien chiens chat chats cheval chevaux vache vaches cochon cochons mouton poule poules oiseau oiseaux poisson poissons requin baleine dauphin loup ours renard cerf sanglier insecte insectes abeille abeilles fourmi fourmis papillon mouche mouches moustique araignee ver de terre escargot grenouille serpent lezard tortue crocodile caiman chauve souris singe elephant lion tigre girafe zebre kangourou panda loutre castor herisson ecureuil lapin souris rat taupe chouette hibou aigle faucon pigeon corbeau manchot pingouin phoque otarie corail meduse crabe homard huitre moule pieuvre calmar zoo faune espece especes disparition biodiversite foret forets arbre arbres plante plantes fleur fleurs champignon champignons graine graines pollen ruche nid migration hibernation predateur proie venin domestication domestique sauvage termites cactus mammouth gorille transhumance"),
    ("Corps humain & santé", "corps humain cerveau coeur sang os muscle muscles peau oeil yeux oreille oreilles nez bouche dent dents langue main mains pied pieds jambe jambes bras ventre estomac intestin intestins foie rein reins poumon poumons respiration digestion circulation nerf nerfs neurone memoire sommeil reve douleur maladie maladies virus bacterie bacteries microbe microbes vaccin antibiotique cancer diabete alzheimer allergie allergies fievre grippe rhume sante medecin hopital chirurgie anesthesie groupe sanguin adn gene genes genetique heredite vieillissement esperance de vie naissance bebe grossesse hormones odorat gout toucher vue ouie equilibre voix rire emotion emotions stress peur therapie cellule cellules adolescence epilepsie cardiaque sourd sourds aveugle aveugles sida fecondation pandemie cannabis tabac clonage protheses osteopathie acupuncture allergiques nutrition"),
    ("Espace & astronomie", "espace planete planetes lune soleil etoile etoiles galaxie univers cosmos astronaute astronautes fusee satellite satellites station spatiale mars venus jupiter saturne mercure comete asteroide meteore eclipse constellation telescope astronomie gravite apesanteur orbite systeme solaire voie lactee trou noir annee lumiere apollo ariane spationaute extraterrestres big bang"),
    ("Terre, mers & climat", "volcan volcans seisme seismes tremblement de terre tsunami montagne montagnes glacier glaciers neige avalanche avalanches riviere rivieres fleuve fleuves lac lacs ocean oceans mer mers maree marees vague vagues plage plages ile iles desert deserts sable roche roches pierre pierres mineral mineraux cristal cristaux grotte grottes caverne erosion geologie climat meteo pluie nuages orage tonnerre eclair vent vents tempete ouragan tornade inondation secheresse rechauffement effet de serre atmosphere littoral mediterranee atlantique pacifique polaire arctique antarctique banquise iceberg source sources nappe phreatique printemps phares phare mont blanc auvergne corse canaries nouvelle caledonie polynesie sahara mercantour marais foudre souterraine venise"),
    ("Physique & chimie", "physique chimie atome atomes molecule molecules electron proton neutron energie electrique electricite magnetisme aimant aimants lumiere laser son sons onde ondes frequence pression temperature chaleur froid glace vapeur gaz liquide solide matiere masse poids vitesse acceleration chute pendule optique lentille miroir prisme couleur couleurs arc en ciel pile piles batterie batteries circuit moteur thermique radioactivite nucleaire radiation rayon rayons ultraviolet infrarouge experience experiences laboratoire ballon ballons aerodynamique caoutchouc ceramique ceramiques action reaction nanomonde nanotechnologies fer"),
    ("Histoire & société", "histoire guerre guerres soldat soldats debarquement normandie roi reine chateau chateaux moyen age renaissance revolution empire romain romains grec grecs egypte pharaon pyramide pyramides prehistoire dinosaure dinosaures fossile fossiles archeologie musee art peinture sculpture musique festival cinema theatre livre livres ecriture alphabet langue langues religion islam christianisme judaisme bouddhisme fete noel paques carnaval monnaie argent banque economie commerce publicite television ecole education justice prison police pompier pompiers election democratie ville villes village agriculture paysan voyage voyages pays region patrimoine monument azteques prehistorique prehistoriques calendrier calendriers gaulois louvre grand palais dette banlieues presse journal radio museum concert orgues dessin anime lettre lettres"),
    ("Technologie & transports", "train trains avion avions voiture voitures bateau bateaux navire navires sous marin velo velos moto motos camion camions bus metro tramway helicoptere drone drones robot robots ordinateur ordinateurs informatique numerique programme programmes code intelligence artificielle algorithme telephone telephones smartphone photo photos camera video film films tournage effet speciaux pont ponts tunnel tunnels barrage barrages eolienne eoliennes panneau solaire centrale usine usines machine machines moteur moteurs essence diesel petrole gaz naturel mine mines extraction construction batiment batiments maison maisons gratte ciel ascenseur internet reseau reseaux application applications jeu video jeux video console autoroutes autoroute hydravion hydravions voilier electromenager aeroport aeroports roissy vetements securite routiere tours"),
    ("Alimentation", "aliment aliments alimentation nourriture manger cuisine recette recettes pain fromage fromages lait laitiers beurre yaourt chocolat sucre bonbon bonbons gateau gateaux fruit fruits legume legumes viande viandes oeuf oeufs miel cafe the vin biere sel epice epices saveur saveurs calorie calories vitamine vitamines proteine proteines graisse graisses fermentation levure boulangerie patisserie restaurant restaurants cantine ble farine champagne huile olive agrumes caviar faim"),
    ("Sport & loisirs", "sport sports football rugby tennis course courses natation ski skier surf skate roller escalade randonnee camping peche chasse jeu jeux jouet jouets parc attraction manege montagne russe cirque magie spectacle spectacles danse danser instrument instruments guitare piano violon batterie chant chanter parachute parapente epaves tresors"),
    ("Énergie & environnement", "energie renouvelable renouvelables solaire eolien hydraulique geothermie biomasse hydrogene pile a combustible voiture electrique recyclage tri dechet dechets plastique plastiques verre papier carton compost pollution pollutions biodiversite protection nature parc national reserve espece menacee carbone empreinte ecologique environnement developpement durable charbon"),
]

COMPILED = []
for theme, kws in THEMES:
    pats = []
    for kw in kws.split():
        pats.append((kw, re.compile(r"\b" + re.escape(kw) + r"s?\b")))
    # multi-word phrases first (higher weight)
    COMPILED.append((theme, pats))

def classify(title):
    n = norm(title)
    best, best_score = "Découvertes", 0
    for theme, pats in COMPILED:
        score = 0
        for kw, pat in pats:
            if pat.search(n):
                score += 3 if " " in kw else (2 if len(kw) >= 6 else 1)
        if score > best_score:
            best, best_score = theme, score
    return best

def clean_title(t):
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"^C'est [Pp]as [Ss]orcier\s*[-–|:]\s*", "", t)
    t = re.sub(r"\s*[-–|]\s*C'est [Pp]as [Ss]orcier.*$", "", t)
    t = re.sub(r"\s*\[.*\]\s*$", "", t).strip(" -–|")
    if t.isupper() and len(t) > 8:
        t = t.capitalize()
    return t

vids = []
for line in open("/home/hatch/workspace/cest-pas-sorcier/channel-videos.jsonl"):
    d = json.loads(line)
    vids.append({"id": d.get("id"), "title": d.get("title") or "", "dur": d.get("duration") or 0})

seen = {}
for v in vids:
    if v["dur"] < 1200 or lang(v["title"]) != "fr" or "rocket science" in v["title"].lower():
        continue
    title = clean_title(v["title"])
    key = norm(title).strip()
    if not key:
        continue
    if key in seen and seen[key]["dur"] >= v["dur"]:
        continue
    seen[key] = {"id": v["id"], "title": title, "dur": v["dur"], "theme": classify(title)}
eps = sorted(seen.values(), key=lambda e: norm(e["title"]))
print("episodes:", len(eps))
print(collections.Counter(e["theme"] for e in eps))
json.dump(eps, open("/home/hatch/workspace/cest-pas-sorcier/catalog.json", "w"), ensure_ascii=False)
for e in eps:
    if "ver de terre" in norm(e["title"]):
        print("VER DE TERRE:", e)
