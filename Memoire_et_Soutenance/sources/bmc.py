# -*- coding: utf-8 -*-
"""Corrected Business Model Canvas for VISION Smart Glasses (matplotlib)."""
import sys
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

W, H = 32, 18
fig = plt.figure(figsize=(W, H), dpi=100)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis('off')

INK = '#222222'
COL = {'part': '#C9CCF7', 'act': '#C9CCF7', 'res': '#C9CCF7', 'val': '#F7C6EE',
       'rel': '#FBD7A0', 'can': '#FBD7A0', 'seg': '#FBD7A0', 'cost': '#D9C4F2', 'rev': '#D9C4F2'}


def block(x, y, w, h, title, items, key, fs=12.2, wrap=None):
    ax.add_patch(Rectangle((x, y), w, h, fc='#FBFAF7', ec=INK, lw=1.4))
    ax.add_patch(Rectangle((x, y + h - 1.15), w, 1.15, fc=COL[key], ec=INK, lw=1.4))
    ax.text(x + 0.25, y + h - 0.58, title, fontsize=19, fontweight='bold', va='center', color='#333')
    wrap = wrap or int(w * 8.2)
    cy = y + h - 1.55
    for it in items:
        head = it.startswith('#')
        txt = it[1:] if head else it
        lines = textwrap.wrap(txt, wrap - (0 if head else 2))
        for k, ln in enumerate(lines):
            if head:
                ax.text(x + 0.25, cy, ln, fontsize=fs, fontweight='bold', va='top', color='#333')
            else:
                ax.text(x + 0.42, cy, ('• ' if k == 0 else '   ') + ln, fontsize=fs, va='top', color=INK)
            cy -= fs * 0.0285
        cy -= 0.07
    if cy < y + 0.1:
        print('OVERFLOW', title, round(cy - y, 2), file=sys.stderr)


ax.text(0.5, 17.35, 'BUSINESS MODEL CANVAS', fontsize=34, fontweight='bold', va='center', color='#3A3A3A')
ax.text(12.3, 17.35, 'version 2.0 : VISION Smart Glasses — système de navigation intelligent pour les personnes non-voyantes',
        fontsize=16.5, va='center', color='#3A3A3A')

top, mid_h = 5.6, 11.0
cw = 6.2
xs = [0.5 + i * (cw + 0.05) for i in range(5)]
block(xs[0], top, cw, mid_h, 'Partenaires clés', [
    "#Fournisseurs de composants",
    "Local (Algérie) : ENIE, Condor Electronics, Bomare Company, Stream System, Futurelec",
    "International : RS Components, Mouser Electronics, Digi-Key Electronics",
    "#Partenaires sociaux et institutionnels",
    "Union des aveugles de Mostaganem (organisme d'accueil, tests utilisateurs)",
    "Associations de personnes non-voyantes et malvoyantes",
    "Direction de l'action sociale (DAS)",
    "Université Abdelhamid Ibn Badis / incubateur",
    "#Financement",
    "Algerian Startup Fund (ASF), ANADE",
    "#Services",
    "Algérie Télécom, opérateurs mobiles (SMS d'urgence)",
    "Boutiques d'optique, pharmacies (revente)",
    "Transporteurs et services de colis express",
    "Agences de publicité et de communication",
], 'part')
half = (mid_h - 0.1) / 2
block(xs[1], top + half + 0.1, cw, half, 'Activités clés', [
    "Recherche et développement (IA, IoT, application)",
    "Entraînement et optimisation du modèle YOLOv8 (TFLite)",
    "Développement de l'application mobile et du programme Raspberry Pi",
    "Achat des composants, assemblage et contrôle qualité",
    "Tests avec des utilisateurs non-voyants",
    "Marketing, ventes et gestion des partenariats",
    "Service après-vente, maintenance et mises à jour",
], 'act', fs=10.8)
block(xs[1], top, cw, half, 'Ressources clés', [
    "#Humaines",
    "Ingénieurs IA/IoT, développeurs mobile et embarqué, technicien d'assemblage",
    "#Intellectuelles",
    "Application, modèle IA entraîné, code des lunettes, marque VISION",
    "#Matérielles",
    "PC de développement et d'entraînement, imprimante 3D, stock de composants",
    "#Financières",
    "Autofinancement, ASF / ANADE, subventions",
], 'res', fs=10.6)
block(xs[2], top, cw, mid_h, 'Proposition de valeur', [
    "#Une seule solution qui réunit :",
    "Détection d'obstacles en temps réel (ultrason + vibration), même sans téléphone",
    "Reconnaissance d'objets par IA sur le téléphone, sans internet",
    "Guidage vocal : objets, portes, itinéraires GPS",
    "Lecture et traduction de textes (arabe, français, anglais), lecture de codes QR",
    "Commande 100 % vocale en arabe, français et anglais",
    "Rappels, historique des objets vus avec carte",
    "Sécurité : détection de chute, SOS avec SMS de position et appel, alerte batterie",
    "#Pourquoi nous ?",
    "Prix accessible (67 000 DA) face aux solutions importées (OrCam, Envision : plusieurs milliers d'euros)",
    "Adaptée à la langue arabe et au contexte algérien",
    "Données personnelles gardées sur le téléphone",
], 'val', fs=12.0)
block(xs[3], top + half + 0.1, cw, half, 'Relation clients', [
    "Formation à la prise en main avec les associations",
    "Assistance vocale intégrée et support téléphonique",
    "Service après-vente, réparation et pièces de rechange",
    "Mises à jour régulières de l'application et du modèle IA",
    "Écoute des retours utilisateurs pour améliorer le produit",
], 'rel', fs=11.8)
block(xs[3], top, cw, half, 'Canaux de distribution', [
    "Vente directe : site web, réseaux sociaux, téléphone",
    "Associations de non-voyants et écoles spécialisées",
    "Boutiques d'optique, pharmacies, centres médicaux",
    "Salons, événements et campagnes de sensibilisation",
    "SMS (Mobilis, Ooredoo, Djezzy), flyers, cartes de visite",
], 'can', fs=11.8)
block(xs[4], top, cw, mid_h, 'Segments clients', [
    "#Utilisateurs",
    "Personnes non-voyantes",
    "Personnes malvoyantes",
    "#Acheteurs / prescripteurs",
    "Familles et aidants",
    "Associations et ONG de personnes non-voyantes",
    "Écoles spécialisées pour non-voyants",
    "Hôpitaux et cliniques ophtalmologiques",
    "Direction de l'action sociale (équipement des bénéficiaires)",
    "#Recherche",
    "Laboratoires de technologies d'assistance",
], 'seg')

bw = (W - 1.0 - 0.1) / 2
block(0.5, 0.3, bw, 5.1, 'Structure de coûts', [
    "#Coûts fixes : loyer, salaires (5 à 6 postes), expert-comptable, avocat, télécom, énergie, marketing, amortissement du matériel (1,96 M DA)",
    "#Coûts variables : composants ≈ 57 500 DA par paire en année 1 (Raspberry Pi, caméra, capteurs, vibreurs, batterie, monture TR90), emballage, livraison",
    "#Besoin de financement : trésorerie négative les 2 premières années (≈ 9,2 M DA) → financement ASF / apport ≈ 10 M DA",
], 'cost', fs=12.4, wrap=118)
block(0.6 + bw, 0.3, bw, 5.1, 'Sources de revenus', [
    "Vente des lunettes intelligentes : 67 000 DA (500 paires en année 1 → 3 000 en année 5)",
    "Maintenance et réparation : 5 000 DA par intervention",
    "Abonnement annuel mises à jour premium : 3 000 DA",
    "Vente d'accessoires et de pièces de rechange",
    "Chiffre d'affaires prévu : 33,8 M DA (année 1) → 275 M DA (année 5)",
], 'rev', fs=12.4, wrap=118)

out = sys.argv[1] if len(sys.argv) > 1 else 'BMC.png'
fig.savefig(out, dpi=100)
print('saved', out)
