# Smart Glasses — نظارة ذكية للمكفوفين / Lunettes intelligentes pour non-voyants

Raspberry Pi glasses + Android app (Expo / React Native) that help a blind user:
object recognition, text reading & translation, obstacle warnings, wall/door/stairs scan,
street navigation, voice commands (Arabic / French / English), reminders, history,
low-battery SMS and emergency call to a guardian.

📄 Full technical file: [Dossier_Technique_FR_AR.pdf](Dossier_Technique_FR_AR.pdf)

## Folders
| Folder | Content |
|---|---|
| `pi/` | Raspberry Pi code (`glasses.py`, `setup.sh`, systemd service, wiring) |
| `app/` | Android app (Expo SDK 58, React Native, TypeScript) |

## Raspberry Pi
```bash
scp -r pi pi@<PI_IP>:/home/pi/glasses
ssh pi@<PI_IP>
cd /home/pi/glasses && bash setup.sh
```

## App
```bash
cd app
npm install
npx expo prebuild --platform android
npx expo run:android --variant release
```
Requires Node.js, Android Studio (SDK + JDK). On Windows, build from a short path (e.g. `C:\sg\app`) to avoid long-path errors.

## Model training (Google Colab)
`training/` holds 3 notebooks to fine-tune YOLOv8n on COCO at 320 px and export the TFLite file used by the app:
1. `1_prepare_coco.ipynb`: download a COCO subset and convert it to YOLO format
2. `2_finetune_yolov8.ipynb`: fine-tune (with resume support)
3. `3_evaluate_export.ipynb`: before/after comparison, TFLite export, shape check `[1, 84, 2100]`
