# -*- coding: utf-8 -*-
"""Generate the corrected training notebook (not executed here)."""
import json
import sys

cells = []


def md(t):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": t.strip("\n").splitlines(True)})


def code(t):
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                  "source": t.strip("\n").splitlines(True)})


md("""
# VISION Smart Glasses — Entraînement corrigé de YOLOv8n (COCO, 320 px)

Ce carnet remplace l'ancien carnet d'entraînement. **Pourquoi une correction ?** Lors du premier essai, le modèle
affiné était **moins bon** que le modèle de départ :

| | Avant (yolov8n.pt) | Après (ancien essai) |
|---|---|---|
| mAP@50 | 0.371 | 0.331 |
| mAP@50-95 | 0.250 | 0.204 |

**Causes** : taux d'apprentissage trop élevé (`lr0 = 0.002` avec AdamW) qui efface ce que le modèle avait appris sur
les 118 000 images de COCO, un échauffement (*warmup*) des biais trop fort, et seulement 8 000 images.

**Corrections** :
1. Optimiseur **SGD** avec `lr0 = 0.001` (≈ 10× plus faible en pratique) et `warmup_bias_lr = 0` ;
2. **15 000 images** d'entraînement au lieu de 8 000 ;
3. évaluation du modèle de départ et du modèle affiné **dans les mêmes conditions** ;
4. **choix automatique** du meilleur modèle : si l'affinage n'améliore pas, on garde `yolov8n.pt` ;
5. **graphes** : précision, rappel, F1-score (avant / après, par époque, par classe), courbes P, R, F1, PR et matrice de confusion,
   enregistrés dans Google Drive pour le mémoire.

> Exécution : **Exécution → Tout exécuter** sur un GPU T4 (Exécution → Modifier le type d'exécution → T4 GPU).
> Durée indicative : 1 à 2 heures. Si Colab se déconnecte, relancez avec `RESUME = True` (partie 3).
""")

md("## Partie 1 — Préparation")
code("""
!nvidia-smi -L
!pip install -q ultralytics fiftyone
import ultralytics
ultralytics.checks()
""")
code("""
# Google Drive garde les données et les modèles si Colab se déconnecte
from google.colab import drive
drive.mount('/content/drive')

import os
DRIVE = '/content/drive/MyDrive/SmartGlasses_YOLO'
FIG   = f'{DRIVE}/figures'            # graphes pour le mémoire
os.makedirs(FIG, exist_ok=True)
print('Sauvegarde dans :', DRIVE)
""")
code("""
# ---------------- Paramètres (corrigés) ----------------
MODE      = "subset"          # "subset" (recommandé) ou "full" (COCO complet, ~20 Go)
MAX_TRAIN = 15000             # CORRIGÉ : 8000 -> 15000 images pour limiter l'oubli
MAX_VAL   = 1000
DATA_DIR  = '/content/coco_subset_v2'

MODEL    = "yolov8n.pt"       # modèle de départ, pré-entraîné sur COCO
IMGSZ    = 320                # même taille que l'application
EPOCHS   = 30
BATCH    = 64
OPTIM    = "SGD"              # CORRIGÉ : SGD est plus stable qu'AdamW pour affiner YOLO
LR0      = 0.001              # CORRIGÉ : 0.002 (AdamW) détruisait les poids pré-entraînés
FREEZE   = 10                 # le backbone (10 premières couches) reste figé
PATIENCE = 10
RUNS     = f"{DRIVE}/runs"
NAME     = "finetune_320_v2"  # nouveau nom : l'ancien essai reste intact

# Classes utiles à une personne aveugle (noms officiels COCO)
CLASSES = [
    "person", "bicycle", "car", "motorcycle", "bus", "truck", "traffic light", "stop sign",
    "fire hydrant", "bench", "dog", "cat", "chair", "couch", "bed", "dining table", "toilet",
    "potted plant", "tv", "laptop", "cell phone", "bottle", "cup", "backpack", "handbag",
    "suitcase", "umbrella", "refrigerator", "sink", "oven", "book", "clock",
]
""")
code("""
from ultralytics import YOLO
COCO80 = list(YOLO(MODEL).names.values())
missing = [c for c in CLASSES if c not in COCO80]
assert not missing, f'Noms absents de COCO : {missing}'
print(len(COCO80), 'classes COCO ;', len(CLASSES), 'classes prioritaires')
""")
code("""
# Téléchargement du sous-ensemble COCO (images contenant au moins une classe prioritaire).
# Toutes les annotations des 80 classes sont gardées, avec les identifiants officiels.
import fiftyone as fo
import fiftyone.zoo as foz

if MODE == "subset" and not os.path.exists(f"{DATA_DIR}/data.yaml"):
    for split, fo_split, n in [("train", "train", MAX_TRAIN), ("val", "validation", MAX_VAL)]:
        ds = foz.load_zoo_dataset(
            "coco-2017", split=fo_split, label_types=["detections"],
            classes=CLASSES, max_samples=n, shuffle=True, seed=42,
            dataset_name=f"coco-sg-v2-{split}", drop_existing_dataset=True,
        )
        print(split, len(ds), "images")
        ds.export(export_dir=DATA_DIR, dataset_type=fo.types.YOLOv5Dataset,
                  label_field="ground_truth", split=split, classes=COCO80)
""")
code("""
import yaml, glob
if MODE == "subset":
    cfg = {"path": DATA_DIR, "train": "images/train", "val": "images/val",
           "names": {i: n for i, n in enumerate(COCO80)}}
    yaml.safe_dump(cfg, open(f"{DATA_DIR}/data.yaml", "w"), sort_keys=False, allow_unicode=True)
    DATA = f"{DATA_DIR}/data.yaml"
    for split in ["train", "val"]:
        print(split, len(glob.glob(f"{DATA_DIR}/images/{split}/*")), "images,",
              len(glob.glob(f"{DATA_DIR}/labels/{split}/*.txt")), "fichiers d'annotations")
else:
    DATA = "coco.yaml"
print("Fichier de données :", DATA)
""")

md("## Partie 2 — Modèle de départ (référence)")
code("""
import json

def evaluate(weights, name):
    \"\"\"Évalue un modèle et renvoie précision, rappel, F1, mAP + objet métriques.\"\"\"
    m = YOLO(weights).val(data=DATA, imgsz=IMGSZ, batch=BATCH, plots=True,
                         project=RUNS, name=name, exist_ok=True, verbose=False)
    p, r = float(m.box.mp), float(m.box.mr)
    res = {"precision": p, "recall": r, "f1": 2 * p * r / (p + r) if p + r else 0.0,
           "mAP50": float(m.box.map50), "mAP50-95": float(m.box.map)}
    return res, m

base, m_base = evaluate(MODEL, "baseline_320")
json.dump(base, open(f"{DRIVE}/baseline_v2.json", "w"), indent=2)
print("Modèle de départ :", {k: round(v, 3) for k, v in base.items()})
""")

md("## Partie 3 — Affinage (fine-tuning) corrigé")
code("""
RESUME = False   # mettre True uniquement après une déconnexion de Colab

if RESUME:
    YOLO(f"{RUNS}/{NAME}/weights/last.pt").train(resume=True)
else:
    YOLO(MODEL).train(
        data=DATA, epochs=EPOCHS, imgsz=IMGSZ, batch=BATCH,
        optimizer=OPTIM, lr0=LR0, lrf=0.1, momentum=0.937, weight_decay=0.0005,
        cos_lr=True,
        warmup_epochs=1, warmup_bias_lr=0.0,   # CORRIGÉ : pas de saut de taux au démarrage
        freeze=FREEZE, patience=PATIENCE,
        close_mosaic=10,
        hsv_v=0.5, degrees=5, fliplr=0.5,      # robustesse lumière jour / nuit
        project=RUNS, name=NAME, exist_ok=True,
        save_period=5, cache="ram" if MODE == "subset" else False,
        workers=2, plots=True,
    )
""")

md("## Partie 4 — Évaluation et choix du meilleur modèle")
code("""
BEST = f"{RUNS}/{NAME}/weights/best.pt"
assert os.path.exists(BEST), "Terminez d'abord l'entraînement (partie 3)."
tuned, m_tuned = evaluate(BEST, f"{NAME}_validation")
json.dump(tuned, open(f"{DRIVE}/{NAME}_metrics.json", "w"), indent=2)

import pandas as pd
table = pd.DataFrame({"Avant (yolov8n.pt)": base, "Après (affiné)": tuned})
table["Gain"] = table.iloc[:, 1] - table.iloc[:, 0]
display(table.round(3))

# Choix automatique : on garde l'affiné seulement s'il améliore le mAP@50-95
USE_TUNED = tuned["mAP50-95"] > base["mAP50-95"]
CHOSEN = BEST if USE_TUNED else MODEL
print("✅ Modèle retenu :", "affiné" if USE_TUNED else "yolov8n.pt (le modèle de départ reste meilleur)")
""")

md("## Partie 5 — Graphes pour le mémoire (précision, rappel, F1-score)")
code("""
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({"figure.dpi": 120, "axes.grid": True, "grid.alpha": 0.3})

# 1) Comparaison avant / après
labels = ["Précision", "Rappel", "F1-score", "mAP@50", "mAP@50-95"]
keys = ["precision", "recall", "f1", "mAP50", "mAP50-95"]
x = np.arange(len(labels)); w = 0.38
fig, ax = plt.subplots(figsize=(9, 5))
b1 = ax.bar(x - w/2, [base[k] for k in keys], w, label="Avant (yolov8n.pt)", color="#9AA5B1")
b2 = ax.bar(x + w/2, [tuned[k] for k in keys], w, label="Après affinage", color="#1F6FB2")
ax.bar_label(b1, fmt="%.2f", fontsize=8); ax.bar_label(b2, fmt="%.2f", fontsize=8)
ax.set_xticks(x, labels); ax.set_ylim(0, 1); ax.set_ylabel("Score")
ax.set_title("Performances du modèle avant et après affinage (validation, 320 px)")
ax.legend(); plt.tight_layout(); plt.savefig(f"{FIG}/comparaison_avant_apres.png"); plt.show()
""")
code("""
# 2) Évolution par époque : précision, rappel, F1, mAP
df = pd.read_csv(f"{RUNS}/{NAME}/results.csv"); df.columns = df.columns.str.strip()
P, R = df["metrics/precision(B)"], df["metrics/recall(B)"]
df["F1"] = 2 * P * R / (P + R).replace(0, np.nan)

fig, ax = plt.subplots(1, 2, figsize=(14, 5))
ax[0].plot(df["epoch"], P, label="Précision")
ax[0].plot(df["epoch"], R, label="Rappel")
ax[0].plot(df["epoch"], df["F1"], label="F1-score", lw=2.5)
ax[0].axhline(base["f1"], ls="--", color="gray", label="F1 du modèle de départ")
ax[0].set_title("Précision, rappel et F1-score par époque"); ax[0].set_xlabel("Époque"); ax[0].legend()
ax[1].plot(df["epoch"], df["metrics/mAP50(B)"], label="mAP@50")
ax[1].plot(df["epoch"], df["metrics/mAP50-95(B)"], label="mAP@50-95")
ax[1].axhline(base["mAP50"], ls="--", color="gray", label="mAP@50 de départ")
ax[1].axhline(base["mAP50-95"], ls=":", color="gray", label="mAP@50-95 de départ")
ax[1].set_title("mAP par époque"); ax[1].set_xlabel("Époque"); ax[1].legend()
plt.tight_layout(); plt.savefig(f"{FIG}/metriques_par_epoque.png"); plt.show()

# 3) Courbes de perte
fig, ax = plt.subplots(figsize=(9, 4.5))
for c, l in [("train/box_loss", "box (train)"), ("train/cls_loss", "cls (train)"),
             ("val/box_loss", "box (val)"), ("val/cls_loss", "cls (val)")]:
    ax.plot(df["epoch"], df[c], label=l)
ax.set_title("Fonctions de perte"); ax.set_xlabel("Époque"); ax.legend()
plt.tight_layout(); plt.savefig(f"{FIG}/pertes.png"); plt.show()
""")
code("""
# 4) Précision, rappel et F1 par classe prioritaire (modèle retenu)
m = m_tuned if USE_TUNED else m_base
names = YOLO(CHOSEN).names
p_c, r_c = m.box.p, m.box.r          # par classe (au seuil de F1 maximal)
rows = []
for i, c in enumerate(m.box.ap_class_index):
    n = names[int(c)]
    if n in CLASSES:
        pi, ri = float(p_c[i]), float(r_c[i])
        rows.append({"classe": n, "précision": pi, "rappel": ri,
                     "F1": 2 * pi * ri / (pi + ri) if pi + ri else 0.0, "AP50": float(m.box.ap50[i])})
per = pd.DataFrame(rows).sort_values("F1", ascending=True)
per.to_csv(f"{FIG}/scores_par_classe.csv", index=False)

fig, ax = plt.subplots(figsize=(9, 10))
y = np.arange(len(per))
ax.barh(y - 0.27, per["précision"], 0.27, label="Précision", color="#9AA5B1")
ax.barh(y, per["rappel"], 0.27, label="Rappel", color="#F2A93B")
ax.barh(y + 0.27, per["F1"], 0.27, label="F1-score", color="#1F6FB2")
ax.set_yticks(y, per["classe"]); ax.set_xlim(0, 1)
ax.set_title("Précision, rappel et F1-score par classe prioritaire"); ax.legend(loc="lower right")
plt.tight_layout(); plt.savefig(f"{FIG}/scores_par_classe.png"); plt.show()
display(per.sort_values("F1", ascending=False).round(3))
""")
code("""
# 5) Courbes générées par Ultralytics (F1, précision, rappel, PR, matrice de confusion)
import shutil, matplotlib.image as mpimg
val_dir = f"{RUNS}/{NAME}_validation" if USE_TUNED else f"{RUNS}/baseline_320"
for title, cands in [("Courbe F1-score", ["BoxF1_curve.png", "F1_curve.png"]),
                     ("Courbe de précision", ["BoxP_curve.png", "P_curve.png"]),
                     ("Courbe de rappel", ["BoxR_curve.png", "R_curve.png"]),
                     ("Courbe précision-rappel", ["BoxPR_curve.png", "PR_curve.png"]),
                     ("Matrice de confusion normalisée", ["confusion_matrix_normalized.png"])]:
    f = next((f"{val_dir}/{c}" for c in cands if os.path.exists(f"{val_dir}/{c}")), None)
    if f:
        shutil.copy(f, f"{FIG}/{os.path.basename(f)}")
        plt.figure(figsize=(9, 6.5)); plt.imshow(mpimg.imread(f)); plt.axis("off"); plt.title(title); plt.show()
print("Graphes enregistrés dans :", FIG)
""")

md("## Partie 6 — Export TensorFlow Lite pour l'application")
code("""
import glob
exported = str(YOLO(CHOSEN).export(format="tflite", imgsz=IMGSZ))   # float32, entrée 320 x 320
out_dir = exported if os.path.isdir(exported) else os.path.dirname(exported)
TFLITE = exported if exported.endswith(".tflite") else glob.glob(f"{out_dir}/*.tflite")[0]
print("Modèle exporté :", TFLITE)
""")
code("""
# Vérification : l'application attend une entrée [1, 3, 320, 320] ou [1, 320, 320, 3] et une sortie [1, 84, 2100]
import tensorflow as tf
it = tf.lite.Interpreter(model_path=TFLITE); it.allocate_tensors()
i, o = it.get_input_details()[0], it.get_output_details()[0]
print("Entrée :", i["shape"], i["dtype"], "| Sortie :", o["shape"], o["dtype"])
assert list(o["shape"]) == [1, 84, 2100], "Format de sortie inattendu"
""")
code("""
# Copie finale (à placer dans app/assets/models/yolov8n.tflite si le modèle affiné a été retenu)
from google.colab import files
final = f"{DRIVE}/yolov8n_{'affine' if USE_TUNED else 'origine'}.tflite"
shutil.copy(TFLITE, final)
print("Enregistré :", final, round(os.path.getsize(final) / 1e6, 1), "Mo")
files.download(final)
""")

nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []},
                                    "kernelspec": {"display_name": "Python 3", "name": "python3"},
                                    "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 0}
out = sys.argv[1]
json.dump(nb, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", out, len(cells), "cells")
