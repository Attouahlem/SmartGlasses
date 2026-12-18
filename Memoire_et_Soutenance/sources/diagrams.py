# -*- coding: utf-8 -*-
"""All UML diagrams of the report (labels in French, the usual language of the thesis)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uml import (FILL, FILL2, FILL3, Canvas, artifact, class_diagram, component, connect, node3d, package, sequence,
                 use_case)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'img'
os.makedirs(OUT, exist_ok=True)
P = lambda n: os.path.join(OUT, n)

# ================================================================== 1. use case
cx1, cx2, w, h = 76, 128, 47, 11.5
rows = [21 + 16.5 * i for i in range(8)]
cases = {
    'auth': (cx1, rows[0], w, h, "S'authentifier\n(empreinte / code)"),
    'voice': (cx1, rows[1], w, h, 'Donner une\ncommande vocale'),
    'guide': (cx1, rows[2], w, h, 'Démarrer / arrêter\nle guidage'),
    'read': (cx1, rows[3], w, h, 'Lire / traduire\nun texte'),
    'rem': (cx1, rows[4], w, h, 'Gérer les rappels'),
    'hist': (cx1, rows[5], w, h, "Consulter\nl'historique"),
    'set': (cx1, rows[6], w, h, 'Configurer\nles paramètres'),
    'sos': (cx1, rows[7], w, h, 'Déclencher un SOS'),
    'detect': (cx2, rows[0] + 6, w, h, 'Reconnaître\nles objets (IA)'),
    'obst': (cx2, rows[1] + 8, w, h, "Être alerté\nd'un obstacle"),
    'dest': (cx2, rows[2] + 10, w, h, 'Se diriger vers\nune destination'),
    'sens': (cx2, rows[3] + 6, w, h, 'Interroger\nles capteurs'),
    'qr': (cx2, rows[4] + 4, w, h, 'Lire un code QR'),
    'meteo': (cx2, rows[5] + 2, w, h, 'Demander la météo'),
    'conn': (cx2, rows[6] + 1, w, h, 'Connecter\nles lunettes'),
    'batt': (cx2, rows[7], w, h, 'Alerte batterie\n(voix + SMS)'),
}
actors = {
    'user': (17, 62, 'Utilisateur\nnon-voyant'),
    'glasses': (183, 28, 'Lunettes\n(Raspberry Pi)'),
    'ext': (183, 88, 'Services\nexternes'),
    'contact': (183, 132, "Contact\nd'urgence"),
}
links = [('user', k) for k in ['auth', 'voice', 'guide', 'read', 'rem', 'hist', 'set', 'sos']]
links += [('glasses', 'obst'), ('glasses', 'sens'), ('glasses', 'conn'), ('glasses', 'detect'),
          ('ext', 'dest'), ('ext', 'meteo'), ('contact', 'sos'), ('contact', 'batt')]
rels = [('guide', 'detect', '«include»'), ('guide', 'obst', '«include»'), ('dest', 'guide', '«extend»'),
        ('sens', 'voice', '«extend»'), ('qr', 'read', '«extend»'), ('meteo', 'voice', '«extend»'),
        ('conn', 'set', '«extend»')]
# the contact's line to SOS crosses the system: draw it last, it is a secondary actor
use_case(P('uc_global.png'), 'Application mobile Smart Glasses', actors, cases, links, rels, size=(200, 158),
         boundary=(44, 8, 112, 146))

# ================================================================== 2. sequences
sequence(P('seq_auth.png'), [
    ('u', 'Utilisateur', 'actor'), ('lock', 'LockGate', 'object'), ('la', 'LocalAuthentication', 'ext'),
    ('os', 'Android (Biometric)', 'ext'), ('app', 'AppTabs', 'object')], [
    ('msg', 'u', 'lock', "ouvre l'application"),
    ('self', 'lock', 'lockEnabled ?'),
    ('msg', 'lock', 'la', 'getEnrolledLevelAsync()'),
    ('ret', 'la', 'lock', 'niveau de sécurité'),
    ('alt', 'aucune sécurité enregistrée'),
    ('ret', 'lock', 'app', 'accès direct + message vocal'),
    ('else', 'empreinte ou code disponibles'),
    ('msg', 'lock', 'la', 'authenticateAsync(fallback code)'),
    ('msg', 'la', 'os', 'BiometricPrompt'),
    ('msg', 'u', 'os', 'pose le doigt / saisit le code'),
    ('ret', 'os', 'la', 'succès / échec'),
    ('ret', 'la', 'lock', 'résultat'),
    ('alt', 'succès'),
    ('msg', 'lock', 'app', 'afficher l\'accueil + « Bienvenue »'),
    ('else', 'échec ou Annuler'),
    ('ret', 'lock', 'u', '« Déverrouillage échoué » / quitter'),
    ('end',),
    ('end',),
], gap=36)

sequence(P('seq_guide.png'), [
    ('u', 'Utilisateur', 'actor'), ('gs', 'GuideScreen', 'object'), ('cam', 'Caméra', 'ext'),
    ('det', 'Detector (YOLO)', 'object'), ('tts', 'VoiceManager', 'object'), ('pi', 'Raspberry Pi', 'ext'),
    ('db', 'Historique (SQLite)', 'ext')], [
    ('msg', 'u', 'gs', '« Démarrer le guidage »'),
    ('msg', 'gs', 'tts', 'sayNow(« Guidage démarré »)'),
    ('loop', 'tant que le guidage est actif'),
    ('msg', 'gs', 'cam', 'takePictureAsync()'),
    ('ret', 'cam', 'gs', 'photo'),
    ('msg', 'gs', 'det', 'detect(photo)'),
    ('ret', 'det', 'gs', 'objets + boîtes'),
    ('self', 'gs', 'position (gauche/devant/droite)'),
    ('opt', 'objet dangereux ou très proche'),
    ('msg', 'gs', 'pi', "{type:'vibrate'}"),
    ('end',),
    ('msg', 'gs', 'tts', 'say(« chaise devant, proche »)'),
    ('msg', 'gs', 'db', 'addHistory(objet, position, GPS)'),
    ('end',),
    ('msg', 'pi', 'gs', "{type:'obstacle', distance_cm}"),
    ('alt', 'distance < 60 cm'),
    ('msg', 'gs', 'tts', 'sayNow(« Attention ! obstacle très proche »)'),
    ('else', 'sinon'),
    ('msg', 'gs', 'tts', 'say(« obstacle / mur à N cm »)'),
    ('end',),
], gap=30)

sequence(P('seq_voice.png'), [
    ('u', 'Utilisateur', 'actor'), ('vm', 'VoiceManager', 'object'), ('stt', 'Reconnaissance\nvocale Android', 'ext'),
    ('ctl', 'Controller', 'object'), ('cp', 'CommandParser', 'object'), ('ask', 'Ask', 'object'), ('pi', 'GlassesClient', 'object')], [
    ('note', 'vm', 'écoute permanente (si activée)'),
    ('msg', 'u', 'stt', '« Vision »'),
    ('ret', 'stt', 'vm', 'texte reconnu'),
    ('msg', 'vm', 'ctl', 'onHandsFreeHeard(texte)'),
    ('alt', 'mot de réveil seul'),
    ('msg', 'ctl', 'vm', 'sayNow(« Je vous écoute »)'),
    ('msg', 'u', 'stt', '« Quelle est la température ? »'),
    ('ret', 'stt', 'ctl', 'texte'),
    ('else', 'pas de mot de réveil'),
    ('self', 'ctl', 'ignoré (sauf SOS / stop)'),
    ('end',),
    ('msg', 'ctl', 'cp', 'parseCommand(texte)'),
    ('ret', 'cp', 'ctl', "{kind:'ask', topic:'temp'}"),
    ('msg', 'ctl', 'ask', 'answer(temp)'),
    ('msg', 'ask', 'pi', 'getGlassesStatus()'),
    ('ret', 'pi', 'ask', 'temp = 24 °C'),
    ('alt', 'lunettes connectées'),
    ('msg', 'ask', 'vm', 'say(« La température est de 24 degrés »)'),
    ('else', 'non connectées'),
    ('msg', 'ask', 'vm', 'say(« capteur non connecté »)'),
    ('end',),
], gap=30)

sequence(P('seq_translate.png'), [
    ('u', 'Utilisateur', 'actor'), ('ctl', 'Controller', 'object'), ('gs', 'GuideScreen', 'object'),
    ('ts', 'TranslateScreen', 'object'), ('ml', 'ML Kit (OCR +\nTraduction)', 'ext'), ('tts', 'VoiceManager', 'object')], [
    ('note', 'gs', 'le guidage est actif'),
    ('msg', 'u', 'ctl', '« Traduire ce texte »'),
    ('msg', 'ctl', 'gs', 'isRunning()'),
    ('ret', 'gs', 'ctl', 'true (mémorisé)'),
    ('msg', 'ctl', 'ts', "navigate('/translate') + run('translate')"),
    ('self', 'gs', 'arrêt silencieux (écran quitté)'),
    ('msg', 'ts', 'ml', 'recognize(photo)'),
    ('ret', 'ml', 'ts', 'texte original'),
    ('alt', 'aucun texte'),
    ('msg', 'ts', 'tts', 'sayNow(« Aucun texte trouvé »)'),
    ('else', 'texte trouvé'),
    ('msg', 'ts', 'ml', 'translate(texte, langue cible)'),
    ('ret', 'ml', 'ts', 'traduction'),
    ('msg', 'ts', 'tts', 'sayNow(traduction)'),
    ('end',),
    ('self', 'ctl', 'attendre la fin de la lecture'),
    ('msg', 'ctl', 'gs', "navigate('/') + start(silencieux)"),
    ('note', 'gs', 'le guidage reprend'),
], gap=32)

sequence(P('seq_reminder.png'), [
    ('u', 'Utilisateur', 'actor'), ('ctl', 'Controller', 'object'), ('rp', 'ReminderParser', 'object'),
    ('rs', 'ReminderService', 'object'), ('db', 'reminders.db', 'ext'), ('nt', 'Notifications\nAndroid', 'ext')], [
    ('msg', 'u', 'ctl', '« Ajouter un rappel ... demain à 10 h »'),
    ('msg', 'ctl', 'rp', 'parseReminder(phrase)'),
    ('ret', 'rp', 'ctl', '{texte, date, répétition, jours}'),
    ('alt', "pas d'heure comprise"),
    ('msg', 'ctl', 'u', '« À quelle heure ? »'),
    ('msg', 'u', 'ctl', '« à 10 heures »'),
    ('end',),
    ('msg', 'ctl', 'rs', 'addReminder(texte, date, répétition)'),
    ('msg', 'rs', 'nt', 'scheduleNotificationAsync(DATE / DAILY / WEEKLY)'),
    ('ret', 'nt', 'rs', 'id(s)'),
    ('msg', 'rs', 'db', 'INSERT reminders'),
    ('ret', 'ctl', 'u', '« Rappel enregistré : ..., demain à 10:00 »'),
    ('note', 'nt', "à l'heure prévue"),
    ('msg', 'nt', 'rs', 'notification reçue'),
    ('ret', 'rs', 'u', 'vibration + « Rappel : ... »'),
], gap=32)

sequence(P('seq_sos.png'), [
    ('pi', 'Raspberry Pi\n(MPU-6050)', 'ext'), ('al', 'AlertService', 'object'), ('u', 'Utilisateur', 'actor'),
    ('gps', 'Location', 'ext'), ('em', 'EmergencyModule\n(Kotlin)', 'object'), ('c', "Contact d'urgence", 'actor')], [
    ('msg', 'pi', 'al', "{type:'fall'} (ou « Urgence »)"),
    ('msg', 'al', 'u', '« Chute détectée, appel dans 15 s »'),
    ('loop', 'chaque seconde, 15 s'),
    ('msg', 'al', 'pi', "{type:'beep'}"),
    ('end',),
    ('alt', "l'utilisateur annule"),
    ('msg', 'u', 'al', '« Annule » / touche écran'),
    ('ret', 'al', 'u', '« SOS annulé »'),
    ('else', 'délai écoulé'),
    ('msg', 'al', 'gps', 'getPosition()'),
    ('ret', 'gps', 'al', 'lat, lon'),
    ('msg', 'al', 'em', 'sendSms(numéro, lien carte)'),
    ('msg', 'em', 'c', 'SMS « SOS + position »'),
    ('msg', 'al', 'em', 'callPhone(numéro)'),
    ('msg', 'em', 'c', 'appel téléphonique'),
    ('end',),
], gap=32)

sequence(P('seq_nav.png'), [
    ('u', 'Utilisateur', 'actor'), ('ctl', 'Controller', 'object'), ('nav', 'NavService', 'object'),
    ('osm', 'Nominatim\n(OSM)', 'ext'), ('osrm', 'OSRM piéton', 'ext'), ('gps', 'GPS', 'ext'), ('tts', 'VoiceManager', 'object')], [
    ('msg', 'u', 'ctl', '« Je veux aller à la pharmacie »'),
    ('alt', 'objet visible (porte, chaise…)'),
    ('self', 'ctl', 'recherche visuelle (caméra + ultrason)'),
    ('else', 'lieu géographique'),
    ('msg', 'ctl', 'nav', 'startNav(« pharmacie »)'),
    ('msg', 'nav', 'osm', 'search(q, autour de la position)'),
    ('ret', 'osm', 'nav', 'coordonnées'),
    ('msg', 'nav', 'osrm', 'route(départ, arrivée)'),
    ('ret', 'osrm', 'nav', 'étapes (manœuvres)'),
    ('msg', 'nav', 'tts', '« Itinéraire : 450 m »'),
    ('loop', 'à chaque nouvelle position'),
    ('msg', 'gps', 'nav', 'watchPosition(pos)'),
    ('alt', 'à 40 m d\'un virage'),
    ('msg', 'nav', 'tts', '« Dans 40 m, tournez à droite »'),
    ('else', 'hors itinéraire (35 m)'),
    ('msg', 'nav', 'osrm', 'recalcul'),
    ('end',),
    ('end',),
    ('msg', 'nav', 'tts', '« Vous êtes arrivé »'),
    ('end',),
], gap=29)

# ================================================================== 3. class diagram
classes = {
    'set': (4, 6, 50, 'Settings', ['lang : Lang', 'translateTo : Lang', 'guardianName : string', 'guardianPhone : string',
                                   'glassesHost : string', 'glassesPort : number', 'batteryAlerts : boolean',
                                   'lockEnabled : boolean', 'handsFree : boolean', 'wakeWord : boolean'],
            ['getSettings()', 'updateSettings(patch)', 'resetSettings()'], 'store'),
    'gc': (62, 6, 56, 'GlassesClient', ['host : string', 'port : number', 'status : GlassesStatus'],
           ['startGlasses()', 'sendToGlasses(msg)', 'measureAhead(ms)', 'onGlassesEvent(cb)'], 'service'),
    'gst': (126, 6, 50, 'GlassesStatus', ['connected : boolean', 'distanceCm : number', 'night : boolean', 'temp : number',
                                         'hum : number', 'gps : Pos', 'lastUpdate : number'], [], None),
    'vm': (62, 52, 56, 'VoiceManager', ['handsFree : boolean', 'listening : boolean'],
           ['listenOnce(ms) : string', 'startHandsFree(cb)', 'say(text) / sayNow(text)', 'stopSpeaking()'], 'service'),
    'ctl': (4, 72, 50, 'Controller', ['controls : Controls'],
            ['runCommand(text)', 'onHandsFreeHeard(text)', 'voiceCommand()', 'saveSpokenReminder(s)'], 'service'),
    'cp': (4, 112, 50, 'CommandParser', [], ['parseCommand(text) : Command'], 'utility'),
    'cmd': (4, 142, 50, 'Command', ['kind : string', 'labels / dest / topic …'], [], None),
    'det': (126, 52, 50, 'Detector', ['model : TFLite', 'sceneModel : TFLite'],
            ['detect(uri) : Detection[]', 'sideOf(d)', 'rangeOf(d)'], 'service'),
    'dt': (126, 90, 50, 'Detection', ['label : string', 'score : number', 'x1, y1, x2, y2 : number'], [], None),
    'rs': (62, 96, 56, 'ReminderService', ['items : Reminder[]'],
           ['addReminder(t, at, rep, days)', 'updateReminder(r, …)', 'deleteReminder(r)', 'parseReminder(s)'], 'service'),
    'rem': (62, 136, 56, 'Reminder', ['id : number', 'text : string', 'at : number', "repeat : 'none'|'daily'|'weekly'",
                                     'days : number[]', 'notifIds : string[]'], [], 'entity'),
    'hs': (126, 124, 50, 'HistoryRepository', [], ['addHistory(kind, label, …)', 'searchHistory(filter)', 'deleteHistory(id)', 'clearHistory()'], 'service'),
    'he': (126, 162, 50, 'HistoryEntry', ['id : number', "kind : 'object'|'text'|'battery'|'sos'", 'label : string',
                                         'detail : string', 'ts : number', 'lat, lon : number'], [], 'entity'),
    'nav': (182, 52, 50, 'NavService', ['state : NavState', 'places : Place[]'],
            ['startNav(query)', 'stopNav()', 'repeatNav()', 'savePlace(name)'], 'service'),
    'al': (182, 96, 50, 'AlertService', ['sos : SosState'], ['startSos()', 'cancelSos()', 'batteryAlert(pct)'], 'service'),
    'tg': (182, 6, 50, 'TargetSearch', ['label : string'], ['startTarget(label)', 'onTargetFrame(dets, cm)', 'stopTarget()'], 'service'),
}
crels = [
    ('ctl', 'cp', 'dep', 'utilise', '', ''), ('cp', 'cmd', 'dep', 'crée', '', ''), ('ctl', 'vm', 'assoc', '', '1', '1'),
    ('ctl', 'rs', 'dep', '', '', ''), ('rs', 'rem', 'comp', '', '1', '0..*'), ('hs', 'he', 'comp', '', '1', '0..*'),
    ('det', 'dt', 'dep', 'produit', '', ''), ('gc', 'gst', 'comp', '', '1', '1'), ('gc', 'set', 'dep', 'lit', '', ''),
    ('tg', 'det', 'dep', '', '', ''),
    ('ctl', 'set', 'dep', '', '', ''), ('al', 'hs', 'dep', '', '', ''),
]
class_diagram(P('class.png'), (238, 204), classes, crels)

# ================================================================== 4. components
c = Canvas(210, 168)
package(c, 4, 10, 136, 152, 'Application mobile (React Native / Expo)')
ui = component(c, 10, 16, 124, 14, 'Écrans (expo-router)', 'Guidage · Traduire · Historique · Rappels · Réglages · LockGate')
cp = component(c, 10, 38, 38, 15, 'CommandParser', 'commands.ts · ask.ts')
ctl = component(c, 53, 38, 38, 15, 'Controller', 'controller.ts')
vm = component(c, 96, 38, 38, 15, 'VoiceManager', 'voice.ts · speech.ts')
det = component(c, 10, 62, 38, 15, 'Detector', 'TFLite YOLOv8')
ocr = component(c, 53, 62, 38, 15, 'OCR / Traduction', 'ML Kit')
nav = component(c, 96, 62, 38, 15, 'NavService', 'nav.ts · target.ts')
rem = component(c, 10, 86, 38, 15, 'ReminderService', 'expo-notifications')
hist = component(c, 53, 86, 38, 15, 'HistoryRepository', 'expo-sqlite')
gc = component(c, 96, 86, 38, 15, 'GlassesClient', 'WebSocket')
al = component(c, 53, 110, 38, 15, 'AlertService', 'batterie · SOS')
wt = component(c, 96, 110, 38, 15, 'Weather', 'Open-Meteo')
em = component(c, 96, 134, 38, 15, 'EmergencyModule', 'Kotlin (SMS, appel)')
package(c, 148, 10, 58, 56, 'Lunettes (Raspberry Pi)', fc='#F3F7F3')
gp = component(c, 152, 17, 50, 14, 'glasses.py', 'serveur WebSocket :8765', fc='#E4F1E4')
sr = component(c, 152, 34, 50, 13, 'Capteurs', 'HC-SR04 · LDR · DHT · MPU · GPS', fc='#E4F1E4')
ac = component(c, 152, 50, 50, 12, 'Actionneurs', 'vibreur · LED · buzzer', fc='#E4F1E4')
package(c, 148, 78, 58, 84, 'Services externes', fc='#F4F4F6')
osm = component(c, 152, 84, 50, 12, 'Nominatim / OSRM', 'OpenStreetMap', fc=FILL3)
stt = component(c, 152, 100, 50, 12, 'Reconnaissance vocale', 'Google (Android)', fc=FILL3)
om = component(c, 152, 116, 50, 12, 'Open-Meteo', 'météo', fc=FILL3)
gsm = component(c, 152, 140, 50, 12, 'Réseau mobile', 'SMS · appel', fc=FILL3)
for a_, b_ in [(ui, ctl), (ctl, cp), (ctl, vm), (ctl, det), (ctl, ocr), (ctl, nav), (rem, hist), (al, hist), (gc, al), (al, em)]:
    connect(c, a_, b_, dashed=True)
# GlassesClient <-> glasses.py: right-angle path through the gap between the packages
c.ax.plot([134, 145, 145, 151.4], [93.5, 93.5, 24, 24], color='#333', lw=0.9)
c.arrow_head(145, 24, 152, 24, 'open', '#333')
c.arrow_head(145, 93.5, 134, 93.5, 'open', '#333')
c.text(177, 63.5, 'WebSocket JSON (Wi-Fi) ↔ GlassesClient', size=5, color='#5E5E66', zorder=5)
connect(c, gp, sr, 'GPIO / I2C / UART', dashed=True, loff=(9, 0))
connect(c, sr, ac, dashed=True)
connect(c, nav, osm, 'HTTPS', dashed=True)
# VoiceManager -> speech recognition service
c.line(134, 45.5, 142, 45.5, dashed=True, color='#333', lw=0.8)
c.line(142, 45.5, 142, 106, dashed=True, color='#333', lw=0.8)
c.line(142, 106, 152, 106, dashed=True, color='#333', lw=0.8, head='open')
connect(c, wt, om, 'HTTPS', dashed=True)
connect(c, em, gsm, dashed=True)
c.text(31, 128, 'Le Controller orchestre\nles services (rappels,\nhistorique, alertes)\nselon la commande.', size=5.4, color='#5E5E66', style='italic')
c.save(P('component.png'))

# ================================================================== 5. deployment
c = Canvas(214, 132)
node3d(c, 6, 12, 92, 112, 'Smartphone Android', fc='#FFFBEA')
c.rect(11, 25, 82, 58, fc='white', round_=0.8, z=2)
c.text(52, 29, '«execution environment» Android 10+ · Hermes JS', size=5.6, color='#5E5E66', zorder=3)
artifact(c, 15, 34, 36, 11, 'SmartGlasses.apk')
artifact(c, 54, 34, 35, 11, 'yolov8n.tflite')
artifact(c, 15, 49, 36, 11, 'scene.tflite (OIV7)')
artifact(c, 54, 49, 35, 11, 'history.db')
artifact(c, 15, 64, 36, 11, 'reminders.db')
artifact(c, 54, 64, 35, 11, 'settings (kv-store)')
c.rect(11, 88, 82, 31, fc='white', round_=0.8, z=2)
c.text(52, 92, '«device» capteurs du téléphone', size=5.6, color='#5E5E66', zorder=3)
c.text(52, 100, 'Caméra · Micro · Haut-parleur', size=6, zorder=3)
c.text(52, 107, 'GPS · Boussole · Flash · Vibreur', size=6, zorder=3)
c.text(52, 114, 'Empreinte · Modem (SMS/appel)', size=6, zorder=3)
node3d(c, 122, 12, 86, 66, 'Raspberry Pi 4 (lunettes)', fc='#F3F7F3')
c.rect(127, 25, 76, 24, fc='white', round_=0.8, z=2)
c.text(165, 29, '«OS» Raspberry Pi OS 64 bits · Python 3.13', size=5.4, color='#5E5E66', zorder=3)
artifact(c, 130, 32, 34, 13, 'glasses.py')
artifact(c, 167, 32, 33, 13, 'glasses.service')
c.rect(127, 53, 76, 21, fc='white', round_=0.8, z=2)
c.text(165, 57, '«devices» GPIO / I2C / UART', size=5.4, color='#5E5E66', zorder=3)
c.text(165, 63.5, 'HC-SR04 · LDR · DHT21 · MPU-6050', size=5.8, zorder=3)
c.text(165, 69.5, 'GPS ATGM332D · vibreur · LED · buzzer', size=5.8, zorder=3)
node3d(c, 122, 92, 40, 32, 'Serveurs Internet', stereo='cloud', fc='#F4F4F6')
c.text(142, 109, 'OSM Nominatim', size=5.6, zorder=3)
c.text(142, 114, 'OSRM · Open-Meteo', size=5.6, zorder=3)
c.text(142, 119, 'Google STT', size=5.6, zorder=3)
node3d(c, 168, 92, 40, 32, 'Google Colab', stereo='cloud', fc='#F4F4F6')
c.text(188, 109, 'entraînement', size=5.6, zorder=3)
c.text(188, 114, 'YOLOv8 → TFLite', size=5.6, zorder=3)
c.line(98, 45, 122, 45, head='open')
c.arrow_head(122, 45, 98, 45, 'open')
c.text(110, 41, 'Wi-Fi (point', size=5.2, color='#5E5E66')
c.text(110, 49.5, "d'accès) WS :8765", size=5.2, color='#5E5E66')
c.line(98, 105, 122, 105, head='open', dashed=True)
c.text(110, 101.5, 'HTTPS (4G)', size=5.2, color='#5E5E66')
c.line(188, 92, 188, 86, dashed=True)
c.line(188, 86, 74, 86, dashed=True)
c.line(74, 86, 74, 76, dashed=True, head='open')
c.text(140, 84, 'fichier .tflite copié dans assets/models', size=5.2, color='#5E5E66', bbox=dict(fc='white', ec='none', pad=0.1))
c.save(P('deployment.png'))

# ================================================================== 6. architecture (layers)
c = Canvas(200, 112)
layers = [
    (6, 'Utilisateur non-voyant', 'commandes vocales · boutons · vibrations · annonces vocales', '#FFF6CC'),
    (28, 'Application mobile React Native', 'Interface · VoiceManager · Controller · SQLite · GPS · OCR · Notifications', '#EEF3FB'),
    (50, 'Module IA (sur le téléphone)', 'YOLOv8n COCO + YOLOv8n Open Images · ML Kit OCR / Traduction', '#F1EEFB'),
    (72, 'Raspberry Pi 4 (Wi-Fi, WebSocket)', 'glasses.py : acquisition des capteurs, réflexe vibration', '#EAF5EA'),
    (94, 'Capteurs et actionneurs', 'Ultrason · LDR · DHT21 · MPU-6050 · GPS · vibreur · LED · buzzer', '#F4F4F6'),
]
for y, t1, t2, fc in layers:
    c.rect(20, y, 160, 15, fc=fc, round_=1.2)
    c.text(100, y + 5, t1, size=7.6, weight='bold')
    c.text(100, y + 10.5, t2, size=6, color='#5E5E66')
for y in (21, 43, 65, 87):
    c.line(100, y, 100, y + 7, head='filled')
    c.arrow_head(100, y + 7, 100, y, 'filled')
c.save(P('architecture.png'))
print('diagrams ok ->', OUT)
