# -*- coding: utf-8 -*-
"""French part of the report. Blocks: ('h1'|'h2'|'h3'|'p', text) ('bul'|'num', [..])
('tbl', rows, widths_cm) ('img', file, caption, width_cm) ('uc', dict) ('screens', [(file, caption, text)]) ('pb',)
**bold** is allowed in text."""

TITLE = "Lunettes intelligentes pour personnes non-voyantes"
SUBTITLE = "Application mobile Smart Glasses : description, conception UML et implémentation"
META = "Master 2 — Intelligence Artificielle et Internet des Objets"
TOC = "Sommaire"
FIG = "Figure"
TAB = "Tableau"

UC_LABELS = {
    'name': "Cas d'utilisation", 'actors': 'Acteurs', 'goal': 'Objectif', 'pre': 'Préconditions',
    'post': 'Postconditions', 'nominal': 'Scénario nominal', 'alt': 'Scénarios alternatifs', 'err': "Scénarios d'erreur",
}

B = []
a = B.append

# =====================================================================================
a(('h1', "1. Description détaillée de l'application mobile"))
a(('p', "L'application mobile constitue l'interface principale du système de lunettes intelligentes destiné à accompagner "
        "les personnes non-voyantes et malvoyantes dans leurs activités quotidiennes. Elle assure la communication entre le "
        "smartphone, les lunettes et le Raspberry Pi, et propose toutes ses fonctionnalités par **commandes vocales** ou par "
        "**boutons adaptés**. Toutes les informations importantes sont annoncées oralement et restent consultables à l'écran."))
a(('p', "Objectif : favoriser l'autonomie de l'utilisateur — reconnaître son environnement, éviter les obstacles, se déplacer, "
        "lire et traduire des textes, gérer ses rappels et prévenir une personne responsable en cas d'urgence. "
        "Le système se présente comme un **assistant intelligent multimodal** qui combine la vision par ordinateur, la "
        "reconnaissance et la synthèse vocales, l'OCR, la géolocalisation et l'Internet des objets."))
a(('img', 'architecture.png', "Architecture fonctionnelle simplifiée du système", 15))

a(('h2', "1.1 Connexion avec le Raspberry Pi et les capteurs"))
a(('p', "Le Raspberry Pi 4 placé sur les lunettes rejoint le point d'accès Wi-Fi du téléphone et exécute un serveur "
        "WebSocket (port 8765 par défaut, modifiable dans les réglages). Il lit les capteurs, réagit localement (vibration) "
        "et envoie chaque seconde un message d'état à l'application."))
a(('tbl', [
    ['Composant', 'Rôle dans le système'],
    ['Capteur ultrasonique HC-SR04', "Mesure la distance des obstacles (2 cm à 4 m). Sous 1 m, le Pi fait vibrer le moteur ; sous 50 cm il ajoute un bip. "
                                     "L'application annonce la proximité (priorité absolue sous 60 cm)."],
    ['Capteur de lumière LDR', "Détecte un environnement sombre ; l'application l'annonce et allume automatiquement le flash du téléphone pendant le guidage et la lecture."],
    ['Capteur DHT21 (AM2301)', "Température et humidité, données à la demande (« Quelle est la température ? »)."],
    ['Module GPS ATGM332D', "Position de secours lorsque le GPS du téléphone est indisponible."],
    ['Centrale inertielle MPU-6050', "Détection de chute (chute libre < 0,4 g suivie d'un choc > 2,5 g en moins d'une seconde) → procédure SOS."],
    ['Moteur vibrant', "Alertes tactiles : obstacle proche, virage (1 impulsion = gauche, 2 = droite), arrivée, rappel."],
    ['LED et buzzer', "Éclairage de nuit, état de connexion, bips du compte à rebours SOS."],
], [4.5, 11.5]))
a(('p', "**Surveillance de la connexion** : l'application se reconnecte automatiquement toutes les 3 secondes. Si aucun "
        "message n'arrive pendant 6 secondes alors que la connexion semble ouverte (Wi-Fi perdu), elle la considère comme "
        "coupée et annonce vocalement « Lunettes déconnectées »."))

a(('h2', "1.2 Démarrage et authentification"))
a(('p', "Au lancement, l'application ouvre directement l'écran de guidage. Si le verrouillage est activé, elle propose "
        "l'authentification par empreinte digitale ; si le téléphone n'a pas de capteur ou si l'empreinte échoue, Android "
        "propose le code de verrouillage du téléphone. L'écran de verrouillage offre deux boutons : **Déverrouiller** "
        "(nouvelle demande) et **Annuler** (quitte sans accéder aux fonctionnalités protégées). Le verrouillage peut être "
        "désactivé dans les réglages ; il revient après une minute passée en arrière-plan."))
a(('p', "**Sécurité** : l'application utilise exclusivement l'API sécurisée d'Android (BiometricPrompt via "
        "expo-local-authentication) ; elle ne voit et n'enregistre jamais l'empreinte ni le code du téléphone. "
        "Les fonctions d'urgence (chute, SOS) restent actives même lorsque l'écran est verrouillé."))

a(('h2', "1.3 Interface d'accueil et commandes vocales"))
a(('p', "La barre de navigation inférieure contient cinq rubriques : **Guidage, Traduire, Historique, Rappels, Réglages**. "
        "L'écran de guidage comporte aussi des raccourcis (Devant moi ?, Lire, Où suis-je ?, Météo, SOS). Chaque écran "
        "annonce son nom à l'ouverture ; chaque bouton est décrit pour le lecteur d'écran TalkBack et produit un retour haptique."))
a(('tbl', [
    ['Exemple de commande (FR)', 'Équivalent arabe', 'Action'],
    ['« Démarrer le guidage »', '« ابدأ التوجيه »', 'Caméra + IA + annonces'],
    ['« Décris ce qui est devant moi »', '« صف ما أمامي »', 'Objets et positions + distance mesurée'],
    ['« Lis ce texte » / « Traduis ce texte »', '« اقرأ » / « ترجم »', 'OCR puis lecture / traduction, retour au guidage'],
    ['« Quelle est la distance de l\'obstacle ? »', '« كم المسافة؟ »', 'Valeur de l\'ultrason'],
    ['« Quelle est la température / l\'humidité / la luminosité ? »', '« درجة الحرارة / الرطوبة / الإضاءة »', 'Valeurs des capteurs'],
    ['« Ajoute un rappel … demain à 10 h »', '« ذكرني … غدا الساعة 10 »', 'Rappel enregistré et confirmé'],
    ['« Affiche mon historique » / « Recherche les chaises détectées hier »', '« السجل »', 'Historique filtré'],
    ['« Où suis-je ? »', '« أين أنا؟ »', 'Adresse actuelle'],
    ['« Je veux aller vers la porte / à la pharmacie »', '« خذني إلى الصيدلية »', 'Recherche visuelle ou itinéraire GPS'],
    ['« Lis le code QR » / « Quelle est la météo ? »', '« اقرأ رمز QR » / « الطقس »', 'Contenu du QR / météo'],
    ['« Où est mon téléphone ? »', '« أين هاتفي؟ »', 'Sonnerie vocale + vibration'],
    ['« Urgence » / « Annule »', '« النجدة » / « إلغاء »', 'SOS / annulation'],
    ['« Active / désactive le microphone »', '« شغّل / أوقف الميكروفون »', 'Écoute permanente on/off'],
], [6.2, 5, 4.8]))

a(('h2', "1.4 Guidage intelligent et reconnaissance de l'environnement"))
a(('p', "Fonctionnalité principale. Pendant le guidage, la caméra prend une photo environ toutes les 0,4 s ; deux modèles "
        "YOLOv8n exécutés **sur le téléphone** (TensorFlow Lite) reconnaissent les objets : le modèle COCO (80 classes : "
        "personne, chaise, table, voiture, ordinateur…) et un modèle Open Images V7 (portes, escaliers, fenêtres, échelles), "
        "utilisé une image sur deux. Pour chaque objet, l'application calcule sa **position** (gauche / devant / droite selon "
        "le centre de la boîte) et une **distance approximative** (taille de la boîte), puis annonce par exemple « Une chaise "
        "devant vous, proche » ou « Une personne à droite ». Les objets dangereux (voitures, escaliers…) déclenchent une "
        "vibration. Chaque annonce est enregistrée dans l'historique avec l'heure et la position GPS."))
a(('p', "**Fusion caméra + ultrason** : la caméra identifie ce qu'est l'objet, l'ultrason mesure la distance réelle. Si "
        "l'ultrason détecte un obstacle alors que la caméra ne voit rien au centre, l'application annonce « mur devant »."))
a(('h3', "Demande d'orientation et choix du chemin"))
a(('bul', [
    "**Objet visible** (« Je veux aller vers la porte / la chaise ») : recherche visuelle. L'application annonce « La porte à droite, tournez à droite » / « avancez tout droit » et, lorsque l'objet est devant et que l'ultrason mesure moins de 80 cm, « Vous êtes arrivé ».",
    "**Pièce d'un bâtiment** (cuisine, chambre, sortie) : le GPS n'étant pas assez précis à l'intérieur, l'application l'explique et cherche une porte.",
    "**Lieu géographique** (pharmacie, supermarché, maison enregistrée) : recherche du lieu (lieux enregistrés → OpenStreetMap Nominatim → géocodeur du téléphone), itinéraire piéton OSRM, puis consignes vocales : « Dans 40 mètres, tournez à droite », recalcul automatique si l'utilisateur s'écarte de 35 m, « Vous êtes arrivé ». Le guidage d'obstacles continue pendant la navigation.",
    "« Répète » redit la dernière consigne, « Où suis-je ? » donne l'adresse, « Arrête la navigation » l'arrête.",
]))
a(('p', "Ce guidage est une **assistance** : il ne remplace pas la canne blanche ni les techniques habituelles de déplacement sécurisé."))

a(('h2', "1.5 Traduction et lecture automatique"))
a(('p', "La commande « Traduire ce texte » ouvre l'écran Traduire, photographie le texte, extrait son contenu par OCR "
        "(ML Kit, sur l'appareil) puis le traduit (ML Kit Translate, hors ligne après téléchargement du modèle) vers l'arabe, "
        "le français ou l'anglais. Le résultat est affiché et lu à voix haute. « Lis ce texte » lit sans traduire (étiquettes, "
        "emballages, boîtes de médicaments). Un mode **Code QR** lit le contenu d'un QR code."))
a(('p', "**Retour automatique** : si le guidage était actif avant la traduction, il est suspendu, puis repris "
        "silencieusement dès que la lecture du résultat est terminée. Les alertes d'obstacle très proche ne sont jamais retardées."))

a(('h2', "1.6 Rappels et notifications"))
a(('p', "Un rappel se crée par la voix (« Rappelle-moi de prendre mes médicaments tous les jours à 8 h », « Ajoute un rappel "
        "pour mon rendez-vous demain à 10 heures ») ou par le formulaire (texte, heure, jour, répétition). Si l'heure manque, "
        "l'application la demande. Chaque rappel contient : description, date, heure, jour et répétition (une fois, chaque jour, "
        "certains jours de la semaine). Les rappels peuvent être consultés, lus à voix haute, **modifiés** et **supprimés** "
        "(confirmation demandée). À l'heure prévue, une notification Android sonne même application fermée ; si l'application "
        "est ouverte, elle annonce « Rappel : … » et fait vibrer les lunettes. Les données sont stockées dans SQLite."))

a(('h2', "1.7 Historique des objets détectés"))
a(('p', "Chaque objet annoncé, chaque texte lu et chaque alerte sont enregistrés avec la date, l'heure, la position relative "
        "et la position GPS. L'écran Historique propose une recherche par nom (« chaise »), des filtres par jour (aujourd'hui, "
        "hier, jours de la semaine, **date précise**) et par moment (matin, après-midi, soir, nuit), combinables, un bouton "
        "**Carte** par résultat, la suppression d'un résultat ou de tout l'historique après confirmation. Recherche vocale : "
        "« Recherche les chaises détectées hier », « Qu'ai-je vu ce matin ? », « Où était la chaise ? »."))

a(('h2', "1.8 Paramètres"))
a(('bul', [
    "**Langue** : arabe, français ou anglais ; change l'interface, la voix, la reconnaissance vocale et les notifications. Les commandes sont comprises dans les trois langues.",
    "**Contact d'urgence** : nom et numéro, modifiables ou supprimables.",
    "**Alertes batterie** : annonce vocale à 20 % et à 10 %, SMS au contact à 20 % (niveau + lien Google Maps) ; bouton « Envoyer un SMS de test ».",
    "**Verrouillage par empreinte** : activable / désactivable.",
    "**Écoute permanente** et **mot de réveil « Vision »**.",
    "**Lunettes** : état de connexion, adresse IP, port, bouton d'enregistrement et d'effacement de la configuration.",
    "**Réinitialiser les préférences** (confirmation demandée).",
]))

a(('h2', "1.9 Gestion intelligente du microphone (VoiceManager)"))
a(('p', "Un gestionnaire vocal centralisé (fichiers voice.ts et speech.ts) contrôle l'ouverture et la fermeture du microphone, "
        "la reconnaissance et la synthèse vocales, afin que deux modules n'utilisent jamais le micro en même temps."))
a(('bul', [
    "**Écoute automatique** : une session de reconnaissance continue est maintenue (dans les limites d'Android). Avec le mot de réveil, une phrase n'est exécutée que si elle commence par « Vision » ; « Vision » seul → « Je vous écoute » puis écoute de la commande. Les mots d'urgence (« Urgence », « Annule », « Stop ») fonctionnent toujours.",
    "**Activation manuelle** : bouton micro ou « Active le microphone » ; arrêt automatique après un silence. « Désactive le microphone » coupe l'écoute permanente.",
    "**Pendant la parole de l'application**, le micro est fermé et ce qui est entendu est ignoré : la voix synthétique n'est jamais prise pour une commande.",
    "**Robustesse** : essai successif des services de reconnaissance du téléphone, téléchargement automatique du pack de langue, message vocal en cas d'échec, temporisation progressive si le service échoue.",
]))

a(('h2', "1.10 Fonctions complémentaires"))
a(('tbl', [
    ['Fonction', 'État', 'Détail'],
    ['Fonction SOS', 'Réalisée', "Commande « Urgence », bouton SOS, détection de chute ; compte à rebours de 15 s annulable, SMS avec position puis appel automatique."],
    ['Lecture des QR codes', 'Réalisée', 'Mode Code QR de l\'écran Traduire (scanner de expo-camera).'],
    ['Localisation du téléphone', 'Réalisée', '« Où est mon téléphone ? » : annonce répétée + vibration + bip des lunettes.'],
    ['Météo', 'Réalisée', 'Open-Meteo : température extérieure et ciel.'],
    ['Description de la scène', 'Réalisée', '« Décris ce qui est devant moi » : objets avec positions + distance mesurée.'],
    ['Lecture d\'emballages', 'Réalisée', 'OCR « Lis ce texte » (les informations médicales doivent être vérifiées).'],
    ['Reconnaissance de personnes', 'Partielle', 'Présence et position d\'une personne, sans identification (respect du consentement).'],
    ['Reconnaissance des billets', 'Perspective', 'Nécessite un jeu de données de billets (DZD, EUR) et un modèle dédié.'],
], [4.2, 2.4, 9.4]))

# =====================================================================================
a(('pb',))
a(('h1', "2. Conception (modélisation UML)"))
a(('p', "Ce chapitre présente la modélisation du système avec le langage UML : acteurs, cas d'utilisation avec leurs "
        "descriptions textuelles, diagrammes de séquence, diagramme de classes, de composants et de déploiement."))
a(('h2', "2.1 Identification des acteurs"))
a(('tbl', [
    ['Acteur', 'Type', 'Description'],
    ['Utilisateur non-voyant', 'Principal', "Personne non-voyante ou malvoyante qui utilise l'application par la voix ou les boutons."],
    ['Lunettes (Raspberry Pi)', 'Secondaire (système)', 'Fournit les mesures des capteurs, détecte les chutes et exécute les vibrations.'],
    ["Contact d'urgence", 'Secondaire', "Proche ou responsable qui reçoit les SMS d'alerte et les appels SOS."],
    ['Services externes', 'Secondaire (système)', 'OpenStreetMap (Nominatim, OSRM), Open-Meteo, reconnaissance vocale Google, réseau mobile.'],
], [4.2, 3.6, 8.2]))
a(('h2', "2.2 Diagramme de cas d'utilisation global"))
a(('img', 'uc_global.png', "Diagramme de cas d'utilisation global", 16))
a(('h2', "2.3 Descriptions textuelles des cas d'utilisation"))

UC = [
    dict(name="S'authentifier", actors='Utilisateur non-voyant (principal)',
         goal="Accéder à l'application de façon sécurisée.",
         pre="L'application est installée ; le verrouillage est activé dans les réglages.",
         post="L'utilisateur accède à l'écran de guidage, ou reste à l'extérieur.",
         nominal=["L'utilisateur ouvre l'application.", "Le système annonce « Posez votre doigt ou saisissez le code ».",
                  "Le système affiche la boîte biométrique Android.", "L'utilisateur pose son doigt.",
                  "Android valide l'empreinte.", "Le système affiche l'accueil et annonce « Bienvenue »."],
         alt=["A1 — Pas de capteur d'empreinte : à l'étape 3, Android propose directement le code du téléphone.",
              "A2 — Aucune sécurité enregistrée sur le téléphone : le système ouvre l'application et l'annonce.",
              "A3 — Verrouillage désactivé : l'accueil s'affiche directement.",
              "A4 — L'utilisateur choisit « Annuler » : l'application se ferme sans afficher les données."],
         err=["E1 — Empreinte non reconnue / code faux : « Déverrouillage échoué », retour à l'écran de verrouillage avec le bouton Déverrouiller.",
              "E2 — Erreur du module biométrique : l'application n'enferme jamais l'utilisateur et ouvre l'accueil."]),
    dict(name='Donner une commande vocale', actors='Utilisateur non-voyant',
         goal='Utiliser une fonction sans toucher l\'écran.',
         pre="Permission micro accordée ; écoute permanente active ou bouton micro pressé.",
         post="La commande est exécutée et son résultat annoncé.",
         nominal=["L'utilisateur dit « Vision ».", "Le système répond « Je vous écoute ».", "L'utilisateur dit sa commande (ex. « Quelle est la température ? »).",
                  "Le service de reconnaissance renvoie le texte.", "Le CommandParser identifie la commande.",
                  "Le Controller exécute l'action correspondante.", "Le système annonce le résultat (« La température est de 24 degrés »)."],
         alt=["A1 — Phrase complète « Vision, quelle heure est-il ? » : exécution directe sans étape 2.",
              "A2 — Mot de réveil désactivé : toute commande reconnue est exécutée.",
              "A3 — Bouton micro : l'écoute s'ouvre pour une seule phrase, avec vibration d'ouverture.",
              "A4 — Mot d'urgence (« Urgence », « Annule ») : exécuté même sans mot de réveil."],
         err=["E1 — Phrase non comprise : « Je n'ai pas compris ».", "E2 — Pack de langue absent : demande de téléchargement + message vocal.",
              "E3 — Pas de réseau / service indisponible : message vocal explicite.", "E4 — Micro refusé : « Autorisez le microphone »."]),
    dict(name='Démarrer le guidage (reconnaissance + obstacles)', actors='Utilisateur, Lunettes (Raspberry Pi)',
         goal="Connaître les objets et obstacles devant soi.",
         pre="Permission caméra accordée ; modèles IA chargés.",
         post="Les objets sont annoncés et enregistrés dans l'historique.",
         nominal=["L'utilisateur dit « Démarrer le guidage » ou appuie sur le bouton.", "Le système annonce « Guidage démarré ».",
                  "Le système prend une photo et exécute YOLO.", "Le système calcule la position et la distance de chaque objet.",
                  "Le système annonce les objets les plus proches (« chaise devant, proche »).", "Le système enregistre l'objet, l'heure et la position GPS.",
                  "Les étapes 3 à 6 se répètent jusqu'à « Stop »."],
         alt=["A1 — Objet dangereux ou très proche : vibration des lunettes avant l'annonce.",
              "A2 — Obstacle mesuré par l'ultrason (< 1 m) : annonce « obstacle à N cm » ou « mur devant » si la caméra ne voit rien.",
              "A3 — Obstacle < 60 cm : annonce prioritaire qui interrompt toute autre parole.",
              "A4 — Environnement sombre (LDR) : le flash du téléphone s'allume."],
         err=["E1 — Caméra refusée : le guidage ne démarre pas, message vocal.", "E2 — Erreur du modèle : message affiché, nouvel essai à l'image suivante.",
              "E3 — Lunettes déconnectées : la caméra continue, « Lunettes déconnectées » est annoncé."]),
    dict(name='Se diriger vers une destination', actors='Utilisateur, Services externes, Lunettes',
         goal="Être guidé jusqu'à un objet proche ou un lieu.",
         pre="Localisation autorisée (lieu géographique) ; caméra (objet proche).",
         post="L'utilisateur est arrivé ou a arrêté le guidage.",
         nominal=["L'utilisateur dit « Je veux aller à la pharmacie ».", "Le système cherche le lieu (lieux enregistrés, puis OpenStreetMap).",
                  "Le système calcule l'itinéraire piéton (OSRM) et annonce la distance.", "Le système suit la position GPS.",
                  "À 40 m d'un virage, il annonce « Dans 40 mètres, tournez à droite » et fait vibrer (2 impulsions).",
                  "À l'arrivée (15 m), il annonce « Vous êtes arrivé »."],
         alt=["A1 — Destination = objet visible (« la porte ») : recherche visuelle, consignes gauche/droite/tout droit, arrivée quand l'ultrason < 80 cm.",
              "A2 — Pièce intérieure (« la cuisine ») : explication des limites du GPS et recherche d'une porte.",
              "A3 — Écart de plus de 35 m (3 fois) : recalcul automatique de l'itinéraire.",
              "A4 — « Répète » / « Où suis-je ? » : rappel de la consigne / adresse."],
         err=["E1 — Lieu introuvable : « Je n'ai pas trouvé ce lieu ».", "E2 — Pas d'internet : « Itinéraire indisponible ».",
              "E3 — Pas de position GPS : « Position inconnue ».", "E4 — Objet non vu pendant 12 s : « Je ne vois pas la porte, tournez lentement »."]),
    dict(name='Lire / traduire un texte', actors='Utilisateur non-voyant',
         goal='Entendre un texte imprimé, traduit ou non.',
         pre='Permission caméra ; modèle de traduction téléchargé une fois (internet).',
         post='Le texte est lu ; l\'activité précédente reprend.',
         nominal=["L'utilisateur dit « Traduis ce texte » pendant le guidage.", "Le système mémorise que le guidage était actif et ouvre l'écran Traduire.",
                  "Le système photographie le texte et l'extrait par OCR.", "Le système traduit vers la langue choisie.",
                  "Le système affiche et lit la traduction.", "Le système revient au guidage et le relance silencieusement."],
         alt=["A1 — « Lis ce texte » : lecture dans la langue d'origine, sans traduction.", "A2 — « Lis le code QR » : lecture du contenu du QR code (12 s max).",
              "A3 — Texte déjà dans la langue cible : lecture directe."],
         err=["E1 — Aucun texte détecté : « Aucun texte trouvé ».", "E2 — Modèle de traduction absent sans internet : message d'erreur affiché.",
              "E3 — Aucun QR code en 12 s : « Aucun code QR trouvé »."]),
    dict(name='Gérer les rappels', actors='Utilisateur non-voyant',
         goal='Créer, consulter, modifier ou supprimer un rappel.',
         pre='Notifications autorisées.',
         post='Le rappel est enregistré (SQLite) et programmé (Android).',
         nominal=["L'utilisateur dit « Ajoute un rappel pour mon rendez-vous demain à 10 heures ».", "Le système extrait le texte, la date et l'heure.",
                  "Le système enregistre le rappel et programme la notification.", "Le système confirme « Rappel enregistré : rendez-vous, demain à 10:00 ».",
                  "À l'heure prévue, une notification sonne et le rappel est annoncé."],
         alt=["A1 — Heure manquante : le système demande « À quelle heure ? » et écoute la réponse.",
              "A2 — « tous les jours / chaque lundi » : rappel répété (déclencheur quotidien ou hebdomadaire).",
              "A3 — Formulaire : texte, heure, jour ou répétition, bouton Ajouter.",
              "A4 — Modifier : bouton Modifier, champs pré-remplis, Enregistrer → nouvelle programmation + confirmation vocale.",
              "A5 — Supprimer : « Supprime le rappel médicament » ou bouton → « Voulez-vous vraiment supprimer ? » → Oui."],
         err=["E1 — Heure passée : « Cette heure est déjà passée ».", "E2 — Heure non comprise : « Je n'ai pas compris l'heure ».",
              "E3 — Hebdomadaire sans jour choisi : « Choisissez au moins un jour ».", "E4 — Alarmes exactes interdites : notification programmée sans précision exacte."]),
    dict(name="Consulter l'historique", actors='Utilisateur non-voyant',
         goal='Retrouver un objet vu, un texte lu ou une alerte.',
         pre="Des enregistrements existent.",
         post='Résultats affichés et/ou annoncés.',
         nominal=["L'utilisateur dit « Recherche les chaises détectées hier ».", "Le système ouvre l'Historique avec les filtres objet = chaise, jour = hier.",
                  "Le système annonce le nombre de résultats.", "L'utilisateur ouvre la Carte d'un résultat."],
         alt=["A1 — Filtres manuels : jour, date précise, moment de la journée, texte, combinables.",
              "A2 — « Qu'ai-je vu ce matin ? » : résumé vocal (objets et nombre de fois).",
              "A3 — Supprimer un résultat ou tout l'historique après confirmation."],
         err=["E1 — Aucun résultat : « Aucun résultat ».", "E2 — Date mal écrite : « Date inconnue, écrivez-la comme 15/12/2026 »."]),
    dict(name='Déclencher un SOS / alerte batterie', actors="Utilisateur, Lunettes, Contact d'urgence",
         goal="Prévenir le contact en cas de danger ou de batterie faible.",
         pre="Contact d'urgence enregistré ; permissions SMS et appel.",
         post='Le contact a reçu un SMS avec la position et un appel.',
         nominal=["Le MPU-6050 détecte une chute (ou l'utilisateur dit « Urgence »).", "Le système annonce « Chute détectée, appel dans 15 secondes » et affiche un compte à rebours.",
                  "Les lunettes bipent chaque seconde.", "À 0, le système récupère la position GPS.",
                  "Il envoie un SMS avec le lien de carte.", "Il appelle automatiquement le contact."],
         alt=["A1 — L'utilisateur dit « Annule » ou touche l'écran : « SOS annulé ».",
              "A2 — Batterie 20 % : annonce vocale + SMS (niveau + position) ; 10 % : annonce vocale seule."],
         err=["E1 — Aucun contact enregistré : « Aucun contact d'urgence ».", "E2 — Pas de position : SMS envoyé avec « ? » à la place du lien.",
              "E3 — SMS refusé par le système : l'appel est tout de même lancé."]),
    dict(name='Configurer les paramètres et connecter les lunettes', actors='Utilisateur, Lunettes',
         goal="Personnaliser l'application.",
         pre='—', post='Les préférences sont enregistrées localement.',
         nominal=["L'utilisateur ouvre Réglages (ou dit « Réglages »).", "Il choisit la langue, le contact, les options d'alerte, de verrouillage et de micro.",
                  "Il saisit l'adresse IP et le port des lunettes.", "Il appuie sur Enregistrer ; le système annonce « Enregistré ».",
                  "Le système se connecte aux lunettes et annonce « Lunettes connectées »."],
         alt=["A1 — Bouton « Envoyer un SMS de test ».", "A2 — Supprimer le contact / effacer la configuration des lunettes / réinitialiser (avec confirmation)."],
         err=["E1 — Adresse incorrecte ou Pi éteint : état « Non connecté », nouvelle tentative toutes les 3 s.",
              "E2 — Port invalide : remplacé par 8765.", "E3 — Voix de la langue absente : message « Installez la voix »."]),
]
for u in UC:
    a(('uc', u))

a(('h2', "2.4 Diagrammes de séquence"))
SEQ = [
    ('seq_auth.png', "Diagramme de séquence « S'authentifier »",
     "Le LockGate interroge le niveau de sécurité du téléphone puis délègue la vérification à la boîte biométrique d'Android ; selon le résultat, il affiche l'accueil ou reste verrouillé."),
    ('seq_voice.png', "Diagramme de séquence « Commande vocale avec mot de réveil »",
     "Le VoiceManager transmet le texte entendu au Controller, qui vérifie le mot de réveil, fait analyser la phrase par le CommandParser puis interroge les données des lunettes."),
    ('seq_guide.png', "Diagramme de séquence « Guidage et alerte d'obstacle »",
     "Boucle photo → détection → annonce → historique ; en parallèle, le Raspberry Pi envoie les obstacles mesurés, annoncés en priorité lorsqu'ils sont à moins de 60 cm."),
    ('seq_translate.png', "Diagramme de séquence « Traduire avec retour au guidage »",
     "Le Controller mémorise l'activité en cours, lance l'OCR et la traduction, attend la fin de la lecture puis relance le guidage silencieusement."),
    ('seq_reminder.png', "Diagramme de séquence « Ajouter un rappel vocal »",
     "La phrase est analysée (texte, date, répétition) ; si l'heure manque, elle est demandée. Le rappel est programmé dans Android et enregistré dans SQLite."),
    ('seq_nav.png', "Diagramme de séquence « Se diriger vers une destination »",
     "Recherche du lieu, calcul d'itinéraire puis suivi GPS avec consignes à l'approche des virages et recalcul en cas d'écart."),
    ('seq_sos.png', "Diagramme de séquence « SOS après une chute »",
     "Compte à rebours annulable de 15 secondes, puis SMS avec la position et appel automatique via le module natif Kotlin."),
]
for f, cap, txt in SEQ:
    a(('img', f, cap, 16))
    a(('p', txt))

a(('h2', "2.5 Diagramme de classes"))
a(('img', 'class.png', 'Diagramme de classes', 16.5))
a(('tbl', [
    ['Classe / module', 'Responsabilité'],
    ['Settings (settings.ts)', 'Préférences persistantes (kv-store SQLite) et notification des changements.'],
    ['Controller (controller.ts)', "Chef d'orchestre : reçoit les phrases, gère le mot de réveil, exécute les commandes, navigue entre les écrans et assure le retour à l'activité précédente."],
    ['CommandParser (commands.ts)', 'Transforme une phrase arabe / française / anglaise en commande typée.'],
    ['VoiceManager (voice.ts, speech.ts)', 'Micro unique : écoute ponctuelle ou permanente, synthèse vocale avec file d\'attente et priorité.'],
    ['GlassesClient (glasses.ts)', 'Connexion WebSocket, reconnexion, chien de garde, état des capteurs, envoi des vibrations.'],
    ['Detector (detector.ts)', 'Chargement des modèles TFLite, prétraitement, décodage YOLO, NMS, position et distance.'],
    ['TargetSearch (target.ts)', 'Guidage intérieur vers un objet visible.'],
    ['NavService (nav.ts)', 'Recherche de lieux, itinéraire OSRM, suivi GPS, consignes vocales et haptiques.'],
    ['ReminderService (reminders.ts)', 'Rappels : analyse des phrases, stockage SQLite, notifications ponctuelles / quotidiennes / hebdomadaires.'],
    ['HistoryRepository (history.ts)', 'Historique SQLite : ajout, recherche filtrée, suppression.'],
    ['AlertService (alerts.ts)', 'Batterie (20 % / 10 %), procédure SOS, détection de chute reçue des lunettes.'],
], [5.2, 10.8]))

a(('h2', "2.6 Diagramme de composants"))
a(('img', 'component.png', 'Diagramme de composants', 16))
a(('p', "L'application est découpée en composants faiblement couplés : les écrans ne parlent qu'au Controller, qui utilise les "
        "services. Les seuls composants qui communiquent avec l'extérieur sont le GlassesClient (WebSocket vers le Raspberry Pi), "
        "le VoiceManager (service de reconnaissance), NavService et Weather (HTTPS) et l'EmergencyModule natif (SMS / appel)."))
a(('h2', "2.7 Diagramme de déploiement"))
a(('img', 'deployment.png', 'Diagramme de déploiement', 16))
a(('p', "Trois nœuds physiques : le smartphone Android (application, modèles IA, bases SQLite), le Raspberry Pi 4 des lunettes "
        "(service systemd glasses.py relié aux capteurs par GPIO, I2C et UART) et les serveurs Internet. Google Colab sert "
        "uniquement à l'entraînement hors ligne du modèle, dont le fichier .tflite est copié dans l'application."))

# =====================================================================================
a(('pb',))
a(('h1', "3. Implémentation"))
a(('p', "En nous appuyant sur la modélisation présentée dans le chapitre précédent, nous présentons ici les outils et les "
        "langages utilisés, la justification des choix techniques, puis notre logiciel à travers ses interfaces et les "
        "composants électroniques des lunettes."))
a(('h2', "3.1 Environnement de développement"))
a(('tbl', [
    ['Élément', 'Caractéristiques'],
    ['Ordinateur de développement', 'PC Windows 11, Node.js, Android Studio (SDK Android, JDK JetBrains Runtime), Python 3.12'],
    ['Téléphones de test', 'POCO (Android récent, arm64) et Redmi 9A (Android 10, armeabi-v7a, 2 Go de RAM)'],
    ['Carte embarquée', 'Raspberry Pi 4, Raspberry Pi OS 64 bits (Debian trixie), Python 3.13'],
    ['Entraînement IA', 'Google Colab (GPU T4), Ultralytics YOLOv8'],
], [5, 11]))
a(('h2', "3.2 Langages utilisés"))
a(('tbl', [
    ['Langage', 'Utilisation dans le projet'],
    ['TypeScript (TSX)', "Tout le code de l'application : écrans, services, logique vocale, IA (plus de 5 000 lignes). Typage statique vérifié par tsc."],
    ['JavaScript', 'Fichiers de configuration (metro.config.js, eslint.config.js) et plugin de configuration Expo (withTtsQuery.js).'],
    ['React / JSX', "Description déclarative des interfaces (composants, hooks, état)."],
    ['Kotlin', 'Module natif Android « emergency » : envoi de SMS et appel téléphonique automatique (API SmsManager, Intent CALL).'],
    ['Java (JVM)', "Plateforme d'exécution de la chaîne de compilation Android : Gradle, Android Gradle Plugin, JDK 17+."],
    ['Groovy / Kotlin DSL', 'Scripts de compilation Gradle (build.gradle) générés et ajustés.'],
    ['C++ (NDK)', 'Code natif des bibliothèques (TensorFlow Lite, Hermes, React Native) compilé avec CMake et Ninja.'],
    ['Python', 'Programme des lunettes (glasses.py, asyncio) et carnets Colab d\'entraînement du modèle.'],
    ['SQL (SQLite)', 'Tables history et reminders : création, requêtes filtrées, migration de schéma.'],
    ['JSON', 'Protocole de messages WebSocket, configuration (app.json, package.json).'],
    ['XML', 'Manifeste Android (permissions, requêtes TTS).'],
    ['Bash', 'Scripts d\'installation du Raspberry Pi (setup.sh) et service systemd.'],
], [3.8, 12.2]))
a(('h2', "3.3 Frameworks et bibliothèques"))
a(('tbl', [
    ['Bibliothèque (version)', 'Rôle'],
    ['React Native 0.88 + React 19.3', 'Framework d\'interface mobile multiplateforme, rendu natif.'],
    ['Expo SDK 58 + expo-router', 'Outils, modules natifs prêts à l\'emploi, navigation par onglets (NativeTabs).'],
    ['Hermes', 'Moteur JavaScript optimisé pour Android.'],
    ['react-native-fast-tflite 3', 'Exécution des modèles TensorFlow Lite sur le téléphone (JSI, sans pont).'],
    ['YOLOv8n (COCO, Open Images V7)', 'Détection d\'objets, 320×320, float32.'],
    ['@react-native-ml-kit (OCR, Translate)', 'Reconnaissance de texte et traduction hors ligne de Google ML Kit.'],
    ['expo-camera', 'Photos du guidage, lecture de QR codes, flash.'],
    ['expo-speech / expo-speech-recognition', 'Synthèse vocale et reconnaissance vocale Android.'],
    ['expo-sqlite (+ kv-store)', 'Bases locales history.db, reminders.db et préférences.'],
    ['expo-notifications', 'Rappels ponctuels, quotidiens et hebdomadaires (alarmes exactes).'],
    ['expo-local-authentication', 'Empreinte digitale / code du téléphone (BiometricPrompt).'],
    ['expo-location / expo-battery / expo-haptics', 'GPS et boussole, niveau de batterie, vibrations du téléphone.'],
    ['websockets, gpiozero, lgpio, smbus2, pyserial, pynmea2, adafruit-dht', 'Côté Raspberry Pi : serveur, GPIO, I2C (MPU-6050), UART (GPS), DHT21.'],
], [6.2, 9.8]))
a(('h2', "3.4 Outils de développement"))
a(('bul', [
    "**Visual Studio Code / Claude Code** : édition du code, assistance au développement.",
    "**Android Studio** : SDK, outils de compilation, émulateur, JDK ; **Gradle**, **CMake** et **Ninja** pour la compilation native.",
    "**Node.js / npm / Expo CLI** : dépendances, prebuild, compilation (expo run:android) ; **ESLint** et **TypeScript** pour la qualité.",
    "**ADB** : installation des APK, captures d'écran, journaux (logcat) ; installation par Bluetooth pour le téléphone sans câble.",
    "**Git / GitHub** : gestion de versions et partage du projet.",
    "**Google Colab + Ultralytics** : fine-tuning de YOLOv8n sur COCO et export TFLite.",
    "**Raspberry Pi Imager, SSH / SCP, systemd** : installation et démarrage automatique du programme des lunettes.",
]))
a(('h2', "3.5 Justification des choix techniques"))
a(('tbl', [
    ['Choix', 'Alternatives', 'Justification'],
    ['React Native + Expo', 'Flutter, Android natif (Kotlin)', "Un seul code TypeScript, nombreux modules natifs (caméra, voix, SQLite, biométrie), accessibilité TalkBack intégrée, possibilité d'écrire un module natif Kotlin si nécessaire."],
    ['IA sur le téléphone (TFLite)', 'IA sur le Raspberry Pi ou sur un serveur', 'Pas de latence réseau ni d\'internet nécessaire, confidentialité des images, le téléphone est plus puissant que le Pi.'],
    ['YOLOv8n 320 px', 'SSD MobileNet, YOLO plus grands', 'Bon compromis précision / vitesse sur téléphone d\'entrée de gamme (Redmi 9A, 32 bits).'],
    ['WebSocket JSON sur Wi-Fi', 'Bluetooth BLE, HTTP, MQTT', 'Communication bidirectionnelle en temps réel, simple, sans broker ; le Pi rejoint le point d\'accès du téléphone.'],
    ['SQLite local', 'Firebase, serveur distant', 'Fonctionne hors ligne, données personnelles conservées sur le téléphone.'],
    ['ML Kit (OCR, traduction)', 'Tesseract, Google Cloud Translate', 'Hors ligne après téléchargement, gratuit, rapide.'],
    ['OpenStreetMap (Nominatim, OSRM)', 'Google Maps API', 'Gratuit, sans clé ni compte, itinéraires piétons.'],
    ['Module natif Kotlin pour SMS / appel', 'Ouvrir l\'application SMS', 'Envoi automatique sans action de l\'utilisateur (indispensable en cas de chute).'],
], [3.8, 3.8, 8.4]))
a(('h2', "3.6 Composants électroniques des lunettes"))
a(('tbl', [
    ['Composant', 'Connexion (BCM)', 'Remarque'],
    ['Raspberry Pi 4', '—', 'Alimenté par une batterie externe 5 V (USB-C).'],
    ['HC-SR04 (ultrasons)', 'Trig GPIO24, Echo GPIO25', 'Diviseur de tension 1 kΩ / 2 kΩ sur Echo (5 V → 3,3 V).'],
    ['Moteur vibrant (module)', 'IN GPIO23', 'Alimentation 5 V, commande 3,3 V.'],
    ['LDR', 'GPIO5 (+ 10 kΩ vers GND)', 'Diviseur de tension lu en numérique : jour / nuit.'],
    ['DHT21 / AM2301', 'DATA GPIO4', 'Pilote noyau dht11 (overlay), résistance de tirage 10 kΩ.'],
    ['MPU-6050', 'SDA GPIO2, SCL GPIO3 (I2C)', 'Accéléromètre / gyroscope, adresse 0x68.'],
    ['GPS ATGM332D + antenne', 'TX → GPIO15 (RXD), RX ← GPIO14 (TXD)', 'UART /dev/serial0, 9600 bauds, trames NMEA.'],
    ['LED nuit / LED état', 'GPIO17 / GPIO27', 'Résistance 220 Ω.'],
    ['Buzzer actif', 'GPIO22', 'Bips de danger et du SOS.'],
], [4.4, 5.2, 6.4]))
a(('p', "Un mode d'essai (--trial) permet de tester les lunettes sans résistances ni LED : seuls les capteurs sans risque sont activés."))

a(('h2', "3.7 Présentation des interfaces"))
SCREENS_FR = [
    ('lock.png', "Écran de verrouillage", "Déverrouillage par empreinte ou code du téléphone, boutons Déverrouiller et Annuler, entièrement vocal."),
    ('guide.png', "Écran Guidage", "Caméra avec boîtes des objets détectés, état des lunettes, mesures (distance, lumière, température, humidité), raccourcis et boutons Démarrer / Quel chemin."),
    ('translate.png', "Écran Traduire", "Modes Texte et Code QR, choix de la langue cible, boutons Lire et traduire / Lire à voix haute, résultat affiché et lu."),
    ('history.png', "Écran Historique", "Recherche, filtres par jour, date précise et moment de la journée, bouton Carte et suppression."),
    ('reminders.png', "Écran Rappels", "Rappel par la voix, formulaire avec répétition (une fois, chaque jour, chaque semaine), liste avec Modifier / Supprimer."),
    ('settings.png', "Écran Réglages", "Langue, contact d'urgence, alertes batterie et SMS de test, empreinte, écoute permanente et mot de réveil, IP et port des lunettes."),
]
a(('screens', SCREENS_FR))

a(('h1', "Conclusion et perspectives"))
a(('p', "L'application réalisée répond au cahier des charges : guidage par vision artificielle fusionné avec les capteurs des "
        "lunettes, navigation GPS et intérieure, lecture et traduction, rappels, historique, alertes et SOS, le tout pilotable "
        "à la voix en arabe, français et anglais. Les perspectives sont la reconnaissance des billets de banque, l'estimation de "
        "profondeur par la caméra, un modèle entraîné sur des scènes algériennes et une version iOS."))
