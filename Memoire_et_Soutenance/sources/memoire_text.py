# -*- coding: utf-8 -*-
"""New / corrected texts for the thesis (French)."""

# ------------------------------------------------------------------ résumés (paragraph index -> replacements)
RESUME_FIXES = {
    30: [
        ("et de gérer des rappels (nom, heure, aujourd'hui ou demain)",
         "de lire les codes QR et de gérer des rappels (ponctuels, quotidiens ou hebdomadaires)"),
        ("Enfin, des contacts d'urgence reçoivent un SMS lorsque la batterie atteint 20 % et 10 %.",
         "Enfin, en cas de chute ou sur demande, une procédure SOS envoie un SMS de position puis appelle le "
         "contact d'urgence ; une alerte vocale signale la batterie faible (20 % et 10 %), avec un SMS au contact à 20 %."),
    ],
    42: [
        ("and manage reminders (name, time, today or tomorrow)",
         "read QR codes and manage reminders (one-time, daily or weekly)"),
        ("Finally, emergency contacts receive an SMS when the battery reaches 20% and 10%.",
         "Finally, after a fall or on request, an SOS procedure sends an SMS with the location and then calls the "
         "emergency contact; a voice alert warns of low battery (20% and 10%), with an SMS to the contact at 20%."),
    ],
    57: [
        ("ويُحمى برمز ببصمة الإصبع", "ويُحمى ببصمة الإصبع"),
        ("وأن يدير التذكيرات (الاسم والوقت واليوم أو غداً)",
         "وأن يقرأ رموز QR ويدير التذكيرات (لمرة واحدة أو يومية أو أسبوعية)"),
        ("وأخيراً، تصل جهات الاتصال للطوارئ رسالة SMS عند بلوغ البطارية 20% و10%.",
         "وأخيراً، عند السقوط أو عند الطلب، يرسل إجراء الطوارئ رسالة SMS بالموقع ثم يتصل بجهة الطوارئ؛ "
         "وينبّه صوتٌ عند ضعف البطارية (20% و10%)، مع رسالة SMS للمرافق عند 20%."),
    ],
}

ABBREVIATIONS = sorted([
    ('IA', 'Intelligence Artificielle'), ('IoT', 'Internet of Things (Internet des objets)'),
    ('YOLO', 'You Only Look Once'), ('CNN', 'Convolutional Neural Network'),
    ('ANN', 'Artificial Neural Network'), ('SNN', 'Spiking Neural Network'),
    ('LIF', 'Leaky Integrate-and-Fire'), ('RNN', 'Recurrent Neural Network'),
    ('LSTM', 'Long Short-Term Memory'), ('GRU', 'Gated Recurrent Unit'),
    ('GAN', 'Generative Adversarial Network'), ('SSD', 'Single Shot MultiBox Detector'),
    ('R-CNN', 'Region-based Convolutional Neural Network'), ('FPN', 'Feature Pyramid Network'),
    ('NMS', 'Non-Maximum Suppression'), ('mAP', 'mean Average Precision'),
    ('SLAM', 'Simultaneous Localization and Mapping'), ('OCR', 'Optical Character Recognition'),
    ('TTS', 'Text-to-Speech'), ('STT', 'Speech-to-Text'), ('NMT', 'Neural Machine Translation'),
    ('COCO', 'Common Objects in Context'), ('TFLite', 'TensorFlow Lite'),
    ('GPS', 'Global Positioning System'), ('IMU', 'Inertial Measurement Unit'),
    ('LDR', 'Light Dependent Resistor'), ('DHT', 'Digital Humidity and Temperature sensor'),
    ('GPIO', 'General Purpose Input/Output'), ('I2C', 'Inter-Integrated Circuit'),
    ('UART', 'Universal Asynchronous Receiver-Transmitter'), ('SMS', 'Short Message Service'),
    ('SOS', "Signal de détresse (procédure d'urgence)"), ('API', 'Application Programming Interface'),
    ('APK', 'Android Package Kit'), ('JSON', 'JavaScript Object Notation'),
    ('SQL', 'Structured Query Language'), ('UML', 'Unified Modeling Language'),
    ('OSM', 'OpenStreetMap'), ('OSRM', 'Open Source Routing Machine'),
    ('QR', 'Quick Response (code)'), ('BMC', 'Business Model Canvas'), ('BP', 'Business Plan'),
    ('ASF', 'Algerian Startup Fund'), ('DA', 'Dinar algérien'), ('IBS', 'Impôt sur les bénéfices des sociétés'),
    ('WHO / OMS', 'World Health Organization / Organisation mondiale de la santé'),
], key=lambda x: x[0].lower())

INTRO_PLAN = ("Ce mémoire est organisé en quatre chapitres. Le **premier chapitre** présente le contexte de l'étude : "
              "l'organisme d'accueil, le handicap visuel, les difficultés des personnes aveugles et les solutions existantes. "
              "Le **deuxième chapitre** décrit les technologies et les ressources (modèles neuronaux, détection d'objets, lecture, "
              "traduction, bases de données) et justifie nos choix. Le **troisième chapitre** présente l'analyse et la conception "
              "du système avec le langage UML. Le **quatrième chapitre** décrit la réalisation : outils, langages, composants "
              "électroniques, entraînement du modèle, interfaces de l'application et étude économique du projet startup. "
              "Nous terminons par une conclusion générale et des perspectives.")

COMPARE_ROW = ['VISION Smart Glasses (solution proposée)',
               "Lunettes + application : obstacles, objets, guidage, lecture, traduction, rappels, SOS.",
               "- Assistance, ne remplace pas la canne blanche\n- Précision du GPS limitée à l'intérieur\n- Nécessite un smartphone Android",
               'Assistance complète et autonome.']
COMPARE_COMMENT = ("Ce tableau montre que chaque solution existante couvre une partie seulement des besoins (détection de proximité, "
                   "vision assistée ou assistance humaine). La solution proposée réunit ces fonctions dans un seul système, "
                   "fonctionne sans connexion internet pour la détection et la lecture, et reste accessible financièrement.")

SYSTEM_FIXES = [
    ("lorsqu’il atteint 25 %", "lorsqu’il atteint 20 %"),
    ("contenant la localisation GPS et l’état de la batterie.",
     "contenant la localisation GPS et l’état de la batterie ; à 10 %, une seconde alerte vocale est émise. "
     "En cas de chute détectée par l’accéléromètre, ou à la demande de l’utilisateur, une procédure SOS envoie un SMS "
     "de position puis appelle automatiquement le contact d’urgence."),
]

CH1_CONCLUSION = ("Dans ce chapitre, nous avons présenté l'organisme d'accueil, défini la cécité et ses niveaux, puis analysé les "
                  "difficultés quotidiennes des personnes aveugles. L'étude des solutions existantes a montré qu'elles sont souvent "
                  "spécialisées, coûteuses ou dépendantes d'internet. Ces constats justifient la conception d'un système intégré, "
                  "multilingue et accessible, dont les technologies sont présentées dans le chapitre suivant.")

CH2_INTRO = ("Ce chapitre présente les technologies et les ressources sur lesquelles repose notre système : les principaux modèles "
             "neuronaux, les modèles de détection d'objets, de guidage, de lecture et de traduction, ainsi que les bases de données "
             "de référence. Il se termine par la justification des modèles et des bases de données retenus.")

OPEN_IMAGES_V7 = ("La version **Open Images V7** (2022) étend ce jeu de données à environ 600 classes d'objets annotées par boîtes "
                  "englobantes, dont des classes absentes de COCO et utiles pour l'orientation : porte, escalier, fenêtre, échelle. "
                  "Ultralytics fournit un modèle YOLOv8n déjà entraîné sur Open Images V7, que nous utilisons comme second détecteur [53].")

CHOICE_INTRO = ("Après l'étude de ces modèles, nous avons choisi des modèles capables de fonctionner en temps réel **sur le téléphone**, "
                "sans connexion internet et avec une faible consommation : un détecteur YOLOv8n pour la vision, et des modèles "
                "pré-entraînés pour la lecture, la traduction et la voix.")

YOLO_EXTRA = ("Nous utilisons la version **nano (YOLOv8n)**, la plus légère de la famille, avec une entrée de 320 × 320 pixels, convertie "
              "au format TensorFlow Lite. Deux modèles sont embarqués dans l'application : le modèle COCO (80 classes courantes : "
              "personne, chaise, table, voiture…) affiné pour notre usage, et le modèle Open Images V7 pour les portes et les escaliers [53].")

PRETRAINED = [
    "**Lecture (OCR)** : Google ML Kit Text Recognition, exécuté sur le téléphone, sans internet [55].",
    "**Traduction** : Google ML Kit Translate, modèles de traduction téléchargés une fois puis utilisés hors ligne [55].",
    "**Reconnaissance vocale (STT)** et **synthèse vocale (TTS)** : services intégrés à Android, en arabe, français et anglais.",
]

SNN_WHY_NOT = ("Les réseaux SNN, et en particulier le modèle LIF, présentent des avantages intéressants pour les systèmes embarqués : "
               "traitement naturel des signaux temporels, très faible consommation et compatibilité avec les capteurs neuromorphiques. "
               "Cependant, ils n'ont pas été retenus dans la version actuelle : ils nécessitent un matériel neuromorphique (puces ou caméras "
               "à événements) que nous ne possédons pas, leurs outils d'entraînement sont encore peu standardisés et il n'existe pas de "
               "détecteur d'objets SNN pré-entraîné de qualité comparable à YOLOv8. Leur exploitation, par exemple pour traiter les "
               "signaux des capteurs des lunettes, constitue une perspective de ce travail.")

OIV7_CHOICE = ("Open Images V7 complète COCO avec des classes essentielles au déplacement d'une personne aveugle à l'intérieur "
               "des bâtiments (portes, escaliers, fenêtres). Le modèle pré-entraîné correspondant est utilisé sans ré-entraînement.")

ICDAR_ROLE = ("ICDAR 2013 reste une référence pour évaluer la lecture de texte en scène naturelle. Dans notre réalisation, la lecture "
              "repose sur le moteur OCR pré-entraîné de ML Kit : ICDAR n'a donc pas servi à entraîner un modèle, mais constitue une "
              "base possible pour évaluer et améliorer la lecture dans une version future.")

CH2_CONCLUSION = ("Ce chapitre a présenté les modèles d'intelligence artificielle et les bases de données utilisés en vision, en lecture, "
                  "en traduction et en reconnaissance vocale. Nous avons retenu YOLOv8n (COCO et Open Images V7) pour la détection "
                  "d'objets et des modèles pré-entraînés exécutés sur le téléphone pour la lecture, la traduction et la voix. "
                  "Le chapitre suivant présente la conception du système.")

CH3_INTRO = ("Ce chapitre présente l'analyse et la conception de notre système. Nous décrivons d'abord l'architecture générale et les "
             "besoins fonctionnels de l'application mobile, puis nous modélisons le système avec le langage UML : acteurs, diagramme "
             "de cas d'utilisation et descriptions textuelles (scénarios nominaux, alternatifs et d'erreur), diagrammes de séquence, "
             "diagramme de classes de conception, diagramme de composants et diagramme de déploiement.")

UC_COMMENT = ("L'utilisateur non-voyant est l'acteur principal. Les lunettes (Raspberry Pi), le contact d'urgence et les services "
              "externes sont des acteurs secondaires. Toutes les fonctions sont accessibles à la voix ou par des boutons adaptés.")
UC_DESC_INTRO = ("Pour chaque cas d'utilisation important, nous donnons une description textuelle : acteurs, objectif, préconditions, "
                 "scénario nominal, scénarios alternatifs, scénarios d'erreur et postconditions.")
SEQ_INTRO = ("Les diagrammes de séquence suivants montrent les échanges entre l'utilisateur, les composants de l'application, "
             "les lunettes et les services externes pour les scénarios principaux.")
CLASS_COMMENT = ("Le diagramme de classes de conception présente les principales classes (modules TypeScript) de l'application, "
                 "leurs attributs, leurs méthodes et leurs relations. Le tableau suivant résume la responsabilité de chacune.")
CH3_CONCLUSION = ("Ce chapitre a présenté l'architecture du système, ses besoins fonctionnels et sa modélisation UML complète. "
                  "Cette conception sert de base à la réalisation présentée dans le chapitre suivant.")

WIRING_EXTRA = [
    ('bold', "Protocole de communication entre les lunettes et l'application"),
    ('p', "Les messages échangés par WebSocket sont au format JSON. Le tableau suivant résume les messages utilisés."),
    ('tbl', [
        ['Message', 'Sens', 'Contenu'],
        ['status', 'Lunettes → application (chaque seconde)', 'distance_cm, night (jour / nuit), temp, hum, gps {lat, lon, fix}, undervoltage'],
        ['obstacle', 'Lunettes → application', 'distance_cm de l’obstacle proche (déclenche aussi la vibration locale)'],
        ['fall', 'Lunettes → application', 'chute détectée par le MPU-6050 → procédure SOS'],
        ['measure', 'Application ↔ lunettes', 'demande de mesure précise de la distance et réponse {id, cm}'],
        ['vibrate / beep / led', 'Application → lunettes', 'retour haptique (virages, arrivée, rappel), bip, mode de la LED'],
    ], [3, 5, 8], 'Messages WebSocket entre les lunettes et l’application'),
]

TRAINING = [
    ('p', "Le modèle de détection a été préparé sur **Google Colab** (GPU Tesla T4) avec la bibliothèque **Ultralytics** [53]. "
          "Un sous-ensemble de COCO 2017 a été constitué avec FiftyOne : 8 000 images d'entraînement et 1 000 images de validation "
          "contenant au moins l'une des 32 classes utiles à une personne aveugle (personne, voiture, vélo, feu de circulation, chaise, "
          "table, lit, bouteille…), en gardant les annotations des 80 classes."),
    ('tbl', [
        ['Paramètre', 'Premier essai', 'Protocole corrigé'],
        ['Modèle de départ', 'yolov8n.pt (COCO)', 'yolov8n.pt (COCO)'],
        ["Taille d'entrée", '320 × 320', '320 × 320'],
        ["Images d'entraînement", '8 000', '15 000'],
        ['Optimiseur / taux', 'AdamW, lr0 = 0,002', 'SGD, lr0 = 0,001, warmup_bias_lr = 0'],
        ['Époques / patience', '40 / 10', '30 / 10'],
        ['Couches gelées', '10', '10'],
        ['Augmentations', 'luminosité (hsv_v = 0,5), rotation 5°, miroir', 'identiques'],
        ['Choix du modèle final', 'manuel', 'automatique (meilleur mAP@50-95)'],
    ], [4.5, 5.5, 6], "Paramètres d'entraînement du modèle YOLOv8n"),
    ('p', "Les deux modèles ont été évalués sur les 1 000 images de validation (8 463 objets annotés). Le F1-score est la moyenne "
          "harmonique de la précision et du rappel : F1 = 2 × P × R / (P + R)."),
    ('tbl', [
        ['Modèle', 'Précision', 'Rappel', 'F1-score', 'mAP@50', 'mAP@50-95'],
        ['YOLOv8n de départ', '0,552', '0,347', '0,426', '0,371', '0,250'],
        ['YOLOv8n affiné (premier essai)', '0,501', '0,318', '0,389', '0,331', '0,204'],
        ['Écart', '-0,051', '-0,029', '-0,037', '-0,040', '-0,046'],
    ], [5.5, 2.1, 2.1, 2.1, 2.1, 2.1], "Résultats de l'évaluation (validation, 1 000 images, 320 px)"),
    ('img', 'train_map_epochs.png', "Évolution du mAP pendant l'affinage, comparée au modèle de départ", 14),
    ('p', "La figure montre une forte chute du mAP dès les premières époques, puis une remontée lente qui n'atteint jamais le niveau "
          "du modèle de départ. Cette dégradation s'explique par un **taux d'apprentissage trop élevé**, qui a effacé une partie de ce "
          "que le modèle avait appris sur les 118 000 images de COCO (oubli catastrophique), et par le faible nombre d'images utilisées "
          "pour l'affinage."),
    ('img', 'train_f1_curve.png', "Courbe F1-score en fonction du seuil de confiance (modèle affiné)", 12),
    ('p', "La courbe F1 atteint son maximum (0,36 toutes classes confondues) pour un seuil de confiance d'environ 0,22. Les classes les "
          "plus importantes pour l'utilisateur obtiennent de meilleurs scores : bus (AP50 = 0,69), toilettes (0,62), personne (0,59), "
          "chien (0,58), canapé (0,56), moto (0,54), lit (0,49), table (0,47). Les petits objets (livre, télécommande, téléphone) "
          "restent difficiles à 320 pixels."),
    ('img', 'train_pr_curve.png', "Courbe précision-rappel (modèle affiné)", 12),
    ('p', "**Décision** : le modèle affiné étant moins performant, l'application conserve le modèle **YOLOv8n de départ**. Un protocole "
          "corrigé a été préparé (optimiseur SGD, taux d'apprentissage plus faible sans saut au démarrage, 15 000 images, sélection "
          "automatique du meilleur modèle et génération des graphes de précision, de rappel et de F1-score par époque et par classe). "
          "Ses résultats seront intégrés après exécution."),
    ('p', "Dans l'application, le fichier .tflite (entrée 320 × 320, sortie [1, 84, 2100] : 4 coordonnées + 80 classes pour 2 100 "
          "positions) est exécuté avec la bibliothèque react-native-fast-tflite. Chaque photo est redimensionnée, normalisée puis "
          "analysée ; les détections sont filtrées par un seuil de confiance et par suppression des non-maxima (NMS). La position de "
          "chaque objet (gauche, devant, droite) est déduite du centre de sa boîte et sa distance approximative de la hauteur de la "
          "boîte, puis fusionnée avec la mesure du capteur ultrasonique."),
]

SCREENS_INTRO = ("Les figures suivantes présentent les principales interfaces de l'application mobile. Chaque écran annonce son nom à "
                 "l'ouverture et chaque bouton est décrit pour le lecteur d'écran TalkBack.")

BMC_TEXT = ("Le Business Model Canvas résume le modèle économique du projet : la proposition de valeur (une solution complète, "
            "multilingue et accessible), les segments de clients (personnes non-voyantes et malvoyantes, familles, associations, "
            "institutions), les canaux, les partenaires, les ressources et les activités clés, ainsi que la structure des coûts et "
            "les sources de revenus, cohérentes avec le business plan présenté ensuite.")

BP_BLOCKS = [
    ('p', "Le business plan a été établi sur le canevas de l'Algerian Startup Fund (ASF), sur cinq ans. Les hypothèses principales "
          "sont : un prix de vente de 67 000 DA par paire de lunettes (en hausse progressive jusqu'à 90 000 DA), des ventes de 500 "
          "paires la première année jusqu'à 3 000 la cinquième, un coût des composants d'environ 57 500 DA par paire en année 1 "
          "(hausse de 5 % par an), une équipe de 5 personnes puis 6 à 7 avec des techniciens d'assemblage, un investissement initial "
          "de 1 955 000 DA et un taux d'IBS de 19 %."),
    ('tbl', [
        ['En millions de DA', 'Année 1', 'Année 2', 'Année 3', 'Année 4', 'Année 5'],
        ["Chiffre d'affaires", '33,78', '109,10', '156,20', '216,08', '275,23'],
        ['Achats consommés', '28,75', '90,57', '126,84', '166,40', '209,67'],
        ['Marge brute', '5,03', '18,53', '29,36', '49,68', '65,56'],
        ['Charges externes', '1,24', '1,44', '1,68', '1,92', '2,15'],
        ['Salaires et charges', '5,16', '5,80', '5,80', '6,44', '6,44'],
        ['EBITDA', '-1,38', '11,29', '21,88', '41,31', '56,96'],
        ['Résultat net', '-1,66', '8,92', '17,49', '33,23', '45,91'],
        ['Trésorerie fin d’année (sans apport)', '-8,12', '-9,23', '2,50', '29,42', '68,40'],
    ], [5.2, 2.2, 2.2, 2.2, 2.2, 2.2], 'Synthèse du business plan prévisionnel'),
    ('p', "Le projet est déficitaire la première année (démarrage des ventes et investissement), puis devient rentable dès la "
          "deuxième année. La trésorerie reste négative pendant les deux premières années (au plus bas, environ -9,2 millions de DA) : "
          "un **financement d'environ 10 millions de DA** (Algerian Startup Fund, ANADE ou apport des associés) est donc nécessaire. "
          "Le label « startup » permettrait en outre une exonération d'IBS pendant les premières années ; par prudence, elle n'a pas "
          "été intégrée au calcul."),
]

CH4_CONCLUSION = ("Ce chapitre a présenté la réalisation du système : l'environnement, les langages, les bibliothèques et les outils "
                  "utilisés, la justification des choix techniques, les composants électroniques des lunettes, l'entraînement du modèle "
                  "de détection, les interfaces de l'application et l'étude économique du projet startup.")

CONCLUSION = [
    "Ce travail avait pour objectif de concevoir et de réaliser un système intelligent d'assistance pour les personnes non-voyantes, "
    "capable de renforcer leur autonomie et leur sécurité au quotidien.",
    "Nous avons réalisé **VISION Smart Glasses**, composé de lunettes équipées d'un Raspberry Pi et de capteurs (ultrason, lumière, "
    "température et humidité, GPS, accéléromètre), et d'une application mobile Android entièrement pilotable à la voix en arabe, "
    "français et anglais. Le système détecte les obstacles en temps réel, reconnaît les objets grâce à un modèle YOLOv8n exécuté sur "
    "le téléphone, guide l'utilisateur vers un objet ou un lieu, lit et traduit les textes, gère les rappels et l'historique, et "
    "prévient un proche en cas de chute ou de batterie faible.",
    "Ce projet nous a permis de mettre en pratique nos connaissances en intelligence artificielle, en Internet des objets, en "
    "développement mobile et en systèmes embarqués, ainsi que de découvrir la démarche de création d'une startup (BMC et business plan). "
    "Le stage au sein de l'Union des aveugles de Mostaganem nous a aidés à mieux comprendre les besoins réels des utilisateurs.",
    "Plusieurs perspectives sont envisagées pour améliorer le système :",
]
PERSPECTIVES = [
    "la reconnaissance des billets de banque algériens et étrangers ;",
    "l'estimation de la profondeur par la caméra pour mesurer la distance de chaque objet ;",
    "l'entraînement d'un modèle sur des images de scènes algériennes (rues, commerces, transports) ;",
    "l'exploitation de réseaux SNN sur du matériel neuromorphique pour réduire la consommation ;",
    "une version iOS de l'application et des lunettes plus légères (circuit imprimé dédié) ;",
    "une évaluation à grande échelle avec les membres de l'Union des aveugles.",
]
CONCLUSION_END = ("Nous espérons que ce travail contribuera à une meilleure inclusion des personnes non-voyantes, grâce à une technologie "
                  "accessible, adaptée à leur langue et à leur environnement.")

NEW_REFS = [
    "[53] Jocher, G., Chaurasia, A., Qiu, J. Ultralytics YOLOv8, 2023. https://docs.ultralytics.com, Consulté le 10/12/2026.",
    "[54] Kuznetsova, A. et al. (2020). The Open Images Dataset V4. International Journal of Computer Vision, 128, 1956–1981. "
    "https://storage.googleapis.com/openimages/web/index.html, Consulté le 10/12/2026.",
    "[55] Google. ML Kit : Text Recognition v2 et Translation, 2025. https://developers.google.com/ml-kit, Consulté le 10/12/2026.",
    "[56] Meta Platforms. React Native documentation, 2025. https://reactnative.dev, Consulté le 10/12/2026.",
    "[57] Expo. Expo documentation (SDK), 2025. https://docs.expo.dev, Consulté le 10/12/2026.",
    "[58] Google. TensorFlow Lite (LiteRT) guide, 2025. https://ai.google.dev/edge/litert, Consulté le 10/12/2026.",
    "[59] Raspberry Pi Ltd. Raspberry Pi 4 Model B — documentation, 2025. https://www.raspberrypi.com/documentation, Consulté le 10/12/2026.",
    "[60] OpenStreetMap contributors. Nominatim et Open Source Routing Machine (OSRM), 2025. https://nominatim.org, "
    "https://project-osrm.org, Consulté le 10/12/2026.",
    "[61] Open-Meteo. Free weather API, 2025. https://open-meteo.com, Consulté le 10/12/2026.",
    "[62] Algerian Startup Fund. Canevas de business plan, 2023. https://asf.dz, Consulté le 10/12/2026.",
]

TABLE_CAPTIONS = {
    'Composant|Rôle dans le système': 'Rôle des capteurs et actionneurs des lunettes',
    'Exemple de commande (FR)|Équivalent arabe': 'Exemples de commandes vocales',
    'Fonction|État': 'Fonctions complémentaires réalisées',
    'Acteur|Type': 'Acteurs du système',
    'Classe / module|Responsabilité': 'Responsabilités des classes de conception',
    'Élément|Caractéristiques': 'Environnement de développement',
    'Langage|Utilisation dans le projet': 'Langages utilisés dans le projet',
    'Bibliothèque (version)|Rôle': 'Frameworks et bibliothèques utilisés',
    'Choix|Alternatives': 'Justification des choix techniques',
    'Composant|Connexion (BCM)': 'Composants électroniques et leur connexion au Raspberry Pi',
}
