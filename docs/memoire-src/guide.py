# -*- coding: utf-8 -*-
"""Arabic step-by-step guide: GitHub -> PC -> Redmi 9A. Usage: python guide.py out.docx"""
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x14, 0x21, 0x3D)
AMBER = RGBColor(0xC7, 0x7A, 0x00)
RED = RGBColor(0xB0, 0x30, 0x20)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2)
sec.top_margin = sec.bottom_margin = Cm(1.8)


def fonts(style, size, latin='Calibri', cs='Arial', bold=None, color=None):
    style.font.name = latin
    style.font.size = Pt(size)
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.append(rf)
    for k in ('w:ascii', 'w:hAnsi', 'w:eastAsia'):
        rf.set(qn(k), latin)
    rf.set(qn('w:cs'), cs)
    sz = OxmlElement('w:szCs')
    sz.set(qn('w:val'), str(int(size * 2 + 2)))
    rpr.append(sz)
    if bold is not None:
        style.font.bold = bold
        b = OxmlElement('w:bCs')
        rpr.append(b)
    if color is not None:
        style.font.color.rgb = color


st = doc.styles
fonts(st['Normal'], 12.5)
st['Normal'].paragraph_format.space_after = Pt(5)
st['Normal'].paragraph_format.line_spacing = 1.15
fonts(st['Title'], 26, bold=True, color=NAVY)
fonts(st['Heading 1'], 18, bold=True, color=NAVY)
fonts(st['Heading 2'], 14, bold=True, color=NAVY)
st['Heading 1'].paragraph_format.space_before = Pt(16)
st['Heading 1'].paragraph_format.space_after = Pt(8)
st['Heading 2'].paragraph_format.space_before = Pt(10)
for s in ('Heading 1', 'Heading 2'):
    st[s].font.italic = False
    st[s].paragraph_format.keep_with_next = True


def rtl(p):
    ppr = p._p.get_or_add_pPr()
    ppr.insert(0, OxmlElement('w:bidi'))
    return p


def runs(p, text, bold=False, color=None, size=None):
    for part in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text):
        if not part:
            continue
        b, code = bold, False
        if part.startswith('**'):
            part, b = part[2:-2], True
        elif part.startswith('`'):
            part, code = part[1:-1], True
        r = p.add_run(part)
        r.bold = b or None
        if b:
            r._r.get_or_add_rPr().append(OxmlElement('w:bCs'))
        if code:
            r.font.name = 'Consolas'
            r.font.size = Pt(11)
            r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        if color:
            r.font.color.rgb = color
        if size:
            r.font.size = Pt(size)
    return p


def para(text, **kw):
    p = rtl(doc.add_paragraph())
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return runs(p, text, **kw)


def h1(text):
    p = rtl(doc.add_paragraph(style='Heading 1'))
    p.add_run(text)


def h2(text):
    p = rtl(doc.add_paragraph(style='Heading 2'))
    p.add_run(text)


def step(n, text):
    p = rtl(doc.add_paragraph())
    p.paragraph_format.right_indent = Cm(0.2)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f'{n}. ')
    r.bold = True
    r.font.color.rgb = AMBER
    runs(p, text)


def shade_par(p, fill, border='BFC7D5'):
    ppr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    bdr = OxmlElement('w:pBdr')
    for side in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement(f'w:{side}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), '4')
        e.set(qn('w:space'), '4')
        e.set(qn('w:color'), border)
        bdr.append(e)
    ppr.append(bdr)
    ppr.append(shd)


def code(*lines):
    """Left-to-right command box (one paragraph per line, shaded)."""
    for ln in lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.3)
        p.paragraph_format.right_indent = Cm(0.3)
        r = p.add_run(ln)
        r.font.name = 'Consolas'
        r.font.size = Pt(11)
        shade_par(p, 'F3F5F9')
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def note(text, kind='tip'):
    fill, border, label = {'tip': ('EAF6F4', '2A9D8F', '💡 ملاحظة: '),
                           'warn': ('FDEDEA', 'E76F51', '⚠️ انتبهي: ')}[kind]
    p = rtl(doc.add_paragraph())
    runs(p, '**' + label + '**' + text)
    shade_par(p, fill, border)


def table(rows, widths):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t._tbl.tblPr.append(OxmlElement('w:bidiVisual'))
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.width = Cm(widths[j])
            c.text = ''
            p = rtl(c.paragraphs[0])
            runs(p, v, bold=(i == 0), size=11)
            if i == 0:
                tcpr = c._tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd')
                shd.set(qn('w:val'), 'clear')
                shd.set(qn('w:fill'), 'DCE6F2')
                tcpr.append(shd)
    doc.add_paragraph()


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ================================================================== cover
for _ in range(4):
    doc.add_paragraph()
p = rtl(doc.add_paragraph(style='Title'))
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('دليل تثبيت تطبيق VISION Smart Glasses')
p = rtl(doc.add_paragraph())
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
runs(p, 'من GitHub ← إلى الحاسوب (Windows) ← إلى هاتف Redmi 9A أو ACE Buzz 7 Prime+', size=16, color=AMBER, bold=True)
doc.add_paragraph()
p = rtl(doc.add_paragraph())
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
runs(p, 'خطوة بخطوة، مع كل الأوامر جاهزة للنسخ', size=13)
doc.add_paragraph()
table([
    ['الجزء', 'ماذا سنفعل', 'الوقت التقريبي'],
    ['1', 'تثبيت البرامج اللازمة على الحاسوب', '30 – 60 دقيقة (مرة واحدة)'],
    ['2', 'تنزيل المشروع من GitHub', '5 دقائق'],
    ['3', 'بناء ملف التطبيق APK', '20 – 40 دقيقة (أول مرة)'],
    ['4', 'تجهيز الهاتف (Redmi 9A أو Buzz 7 Prime+)', '5 دقائق'],
    ['5', 'تثبيت التطبيق على الهاتف', '2 دقيقتان'],
    ['6', 'أول تشغيل والأذونات', '5 دقائق'],
    ['7', 'ربط النظارة (Raspberry Pi)', '5 دقائق'],
    ['8', 'حل المشاكل الشائعة', '—'],
], [1.6, 9.5, 5.4])
note('إذا كان عندك ملف التطبيق **SmartGlasses.apk** جاهزًا (أرسلته لك صديقتك أو حمّلتِه)، تجاوزي الأجزاء 1 و2 و3، '
     'وابدئي مباشرة من **الجزء 4**.')
note('هاتف Redmi 9A يستعمل معالجًا **32 بت**. لذلك يجب بناء التطبيق بطريقة خاصة (الأمر موجود في الجزء 3). '
     'إذا استعملتِ طريقة البناء العادية، سيظهر خطأ «التطبيق غير متوافق» عند التثبيت.', 'warn')

# ================================================================== 1
page_break()
h1('الجزء 1: تثبيت البرامج اللازمة على الحاسوب')
para('تحتاجين أربعة برامج. ثبّتيها بالترتيب، واقبلي الخيارات الافتراضية في كل مرة.')
h2('1.1 برنامج Git')
step(1, 'افتحي الموقع: `https://git-scm.com/download/win`')
step(2, 'حمّلي «64-bit Git for Windows Setup» وثبّتيه (اضغطي Next حتى النهاية).')
h2('1.2 برنامج Node.js')
step(1, 'افتحي الموقع: `https://nodejs.org`')
step(2, 'حمّلي نسخة **LTS** (رقم 22 أو أحدث) وثبّتيها.')
h2('1.3 برنامج Android Studio')
step(1, 'افتحي الموقع: `https://developer.android.com/studio` وحمّلي Android Studio وثبّتيه.')
step(2, 'افتحيه أول مرة، واختاري **Standard**، واتركيه يحمّل «Android SDK» حتى النهاية.')
step(3, 'من الشاشة الأولى اضغطي **More Actions ← SDK Manager**.')
step(4, 'في تبويب **SDK Tools** ضعي علامة على: **NDK (Side by side)** و **CMake** و **Android SDK Platform-Tools**، ثم اضغطي **Apply**.')
note('Android Studio يحتوي على Java جاهزة (مجلد jbr)، فلا تحتاجين تثبيت Java وحدها.')
h2('1.4 التأكد من أن كل شيء يعمل')
para('افتحي **PowerShell** (اضغطي زر Windows واكتبي PowerShell)، ثم اكتبي هذه الأوامر واحدًا بعد الآخر:')
code('git --version', 'node --version', 'npm --version')
para('إذا ظهر رقم نسخة لكل أمر، فكل شيء جاهز ✅')

# ================================================================== 2
page_break()
h1('الجزء 2: تنزيل المشروع من GitHub')
step(1, 'في PowerShell، اذهبي إلى مجلد قصير الاسم (مهم جدًا في Windows، لأن المسارات الطويلة تسبب أخطاء في البناء):')
code('mkdir C:\\sg', 'cd C:\\sg')
step(2, 'نزّلي المشروع:')
code('git clone https://github.com/Attouahlem/SmartGlasses.git', 'cd SmartGlasses\\app')
step(3, 'ثبّتي مكتبات التطبيق (قد تأخذ بضع دقائق):')
code('npm install')
note('مجلد المشروع يحتوي أيضًا على: `pi` (برنامج النظارة)، و`training` (تدريب الذكاء الاصطناعي)، '
     'و`Memoire_et_Soutenance` (المذكرة والعرض).')
note('إذا كان المشروع منزّلًا من قبل، فلا تعيدي التنزيل. يكفي تحديثه بالأمر `git pull` داخل مجلد SmartGlasses.')

# ================================================================== 3
page_break()
h1('الجزء 3: بناء ملف التطبيق (APK)')
step(1, 'أنشئي مشروع أندرويد من كود التطبيق (داخل مجلد `C:\\sg\\SmartGlasses\\app`):')
code('npx expo prebuild --platform android')
step(2, 'حدّدي مكان Java الموجودة داخل Android Studio:')
code('$env:JAVA_HOME = "C:\\Program Files\\Android\\Android Studio\\jbr"')
step(3, 'ادخلي مجلد android وابدئي البناء **لهواتف 32 بت و64 بت معًا** (ضروري لـ Redmi 9A):')
code('cd android', '.\\gradlew.bat app:assembleRelease -PreactNativeArchitectures=armeabi-v7a,arm64-v8a')
para('البناء الأول طويل (20 إلى 40 دقيقة). انتظري حتى تظهر عبارة **BUILD SUCCESSFUL**.')
step(4, 'ملف التطبيق الجاهز يوجد هنا:')
code('C:\\sg\\SmartGlasses\\app\\android\\app\\build\\outputs\\apk\\release\\app-release.apk')
para('يمكنك تغيير اسمه إلى `SmartGlasses.apk` لتسهيل العثور عليه.')
note('إذا ظهر خطأ متعلق بـ **CMake** أو **NDK**: افتحي SDK Manager (الجزء 1.3، الخطوة 4) وتأكدي أن NDK وCMake مثبّتان، '
     'ثم أعيدي الأمر في الخطوة 3.', 'warn')

# ================================================================== 4
page_break()
h1('الجزء 4 (أ): تجهيز هاتف Redmi 9A')
h2('4.1 تفعيل خيارات المطوّر')
step(1, 'افتحي **الإعدادات ← حول الهاتف**.')
step(2, 'اضغطي على **إصدار MIUI** سبع مرات متتالية، حتى تظهر رسالة «أنت الآن مطوّر».')
h2('4.2 تفعيل تصحيح USB (للتثبيت من الحاسوب)')
step(1, 'افتحي **الإعدادات ← إعدادات إضافية ← خيارات المطوّر**.')
step(2, 'فعّلي **تصحيح USB (USB debugging)**.')
step(3, 'فعّلي **التثبيت عبر USB (Install via USB)**.')
note('في هواتف Xiaomi يطلب خيار «التثبيت عبر USB» أحيانًا تسجيل الدخول بحساب Mi ووجود شريحة SIM في الهاتف. '
     'إذا لم ينجح، استعملي **الطريقة ب** في الجزء 5 (نسخ الملف إلى الهاتف).')
h2('4.3 السماح بتثبيت تطبيقات من خارج المتجر (للطريقة ب)')
step(1, 'عند فتح ملف APK أول مرة سيطلب الهاتف الإذن: اضغطي **الإعدادات ← السماح من هذا المصدر**.')

# ------------------------------------------------------------------ Buzz 7 Prime+
page_break()
h1('الجزء 4 (ب): تجهيز هاتف ACE Buzz 7 Prime+')
para('هذا الهاتف يعمل بنظام Android 14 حسب المعلومات المتوفرة على الإنترنت، وفيه شريحتان. '
     'نفس ملف APK يُستعمل عليه وعلى Redmi 9A. أسماء القوائم قد تختلف قليلًا.')
h2('التثبيت المباشر من الهاتف (الأسهل)')
step(1, 'على الهاتف افتحي صفحة التحميل: `https://github.com/Attouahlem/SmartGlasses/releases`')
step(2, 'حمّلي ملف `SmartGlasses` الذي ينتهي بـ `.apk` من أحدث نسخة في أعلى الصفحة.')
step(3, 'افتحي الملف. إذا طلب الهاتف الإذن: **الإعدادات ← السماح من هذا المصدر**، ثم ارجعي واضغطي **تثبيت**.')
step(4, 'أكملي من الجزء 6 (أول تشغيل والأذونات).')
h2('التثبيت من الحاسوب بالكابل')
step(1, '**الإعدادات ← حول الهاتف**، واضغطي على **رقم الإصدار (Build number)** سبع مرات.')
step(2, '**الإعدادات ← النظام ← خيارات المطوّر**، وفعّلي **تصحيح USB**. ثم اتبعي الطريقة أ في الجزء 5.')
h2('إعدادات مهمة لهذا الهاتف')
step(1, '**الشريحتان:** **الإعدادات ← الشبكة والإنترنت ← شرائح SIM**. اختاري شريحة افتراضية **للمكالمات** وأخرى **للرسائل SMS**، '
        'ولا تتركي «السؤال كل مرة». ابتداءً من النسخة 2.1 يختار التطبيق الشريحة الأولى وحده إذا لم تحدّدي واحدة.')
step(2, '**البطارية:** **الإعدادات ← التطبيقات ← Smart Glasses ← البطارية ← غير مقيّد**، حتى لا يتوقف الاستماع الدائم.')
step(3, '**إذن مرفوض أو رمادي اللون:** **الإعدادات ← التطبيقات ← Smart Glasses**، ثم القائمة ⋮ أعلى الشاشة ← **السماح بالإعدادات المقيّدة**.')
note('إذا لم يكن في الهاتف بوصلة، تعمل الملاحة GPS بشكل عادي، لكن التطبيق لا يقول في البداية هل الطريق أمامك أم خلفك.')

# ================================================================== 5
page_break()
h1('الجزء 5: تثبيت التطبيق على الهاتف')
h2('الطريقة أ: من الحاسوب بالكابل (الأسرع)')
step(1, 'صِلي الهاتف بالحاسوب بكابل USB. على الهاتف اختاري **نقل الملفات**.')
step(2, 'ستظهر على الهاتف رسالة «السماح بتصحيح USB؟». ضعي علامة على «السماح دائمًا» واضغطي **موافق**.')
step(3, 'في PowerShell تأكدي أن الحاسوب يرى الهاتف:')
code('adb devices')
para('يجب أن يظهر رقم الهاتف وبجانبه كلمة **device**. إذا لم يُعرف الأمر `adb`، استعملي المسار الكامل:')
code('& "$env:LOCALAPPDATA\\Android\\Sdk\\platform-tools\\adb.exe" devices')
step(4, 'ثبّتي التطبيق:')
code('adb install -r C:\\sg\\SmartGlasses\\app\\android\\app\\build\\outputs\\apk\\release\\app-release.apk')
para('عندما تظهر كلمة **Success** فالتطبيق مثبّت ✅. إذا ظهرت على الهاتف رسالة تطلب الموافقة على التثبيت، اضغطي **تثبيت**.')
h2('الطريقة ب: نسخ الملف إلى الهاتف (بدون أوامر)')
step(1, 'انسخي ملف `app-release.apk` إلى الهاتف (بالكابل، أو بالبلوتوث، أو عبر Google Drive أو Telegram).')
step(2, 'على الهاتف افتحي تطبيق **مدير الملفات** واضغطي على الملف.')
step(3, 'اسمحي بالتثبيت من هذا المصدر (الجزء 4.3)، ثم اضغطي **تثبيت**.')
note('إذا ظهرت رسالة **«حماية Google Play: تطبيق غير معروف»**، اضغطي **تفاصيل ← التثبيت على أي حال**. '
     'هذا طبيعي لأن التطبيق ليس من المتجر.')

# ================================================================== 6
page_break()
h1('الجزء 6: أول تشغيل والأذونات')
step(1, 'افتحي تطبيق **Smart Glasses**. اقبلي كل الأذونات التي يطلبها:')
table([
    ['الإذن', 'لماذا يحتاجه التطبيق'],
    ['الكاميرا', 'التعرّف على الأشياء، القراءة، رمز QR'],
    ['الميكروفون', 'الأوامر الصوتية'],
    ['الموقع', 'الملاحة GPS، «أين أنا؟»، الموقع في رسالة الطوارئ'],
    ['الإشعارات', 'التذكيرات'],
    ['الرسائل SMS والهاتف', 'رسالة الطوارئ والاتصال التلقائي، وتنبيه البطارية'],
], [4.5, 12])
step(2, 'ثبّتي **صوت اللغة** للنطق: **الإعدادات ← إعدادات إضافية ← اللغات والإدخال ← تحويل النص إلى كلام**، '
        'واختاري «محرّك Google»، وحمّلي العربية والفرنسية.')
step(3, 'للتعرّف على الكلام بدون إنترنت: ثبّتي تطبيق **Speech Services by Google** من Play Store، '
        'ثم حمّلي حزمة **العربية** و**الفرنسية**.')
step(4, 'حتى يعمل الاستماع الدائم ولا يغلقه نظام MIUI: اضغطي مطوّلًا على أيقونة التطبيق ← **معلومات التطبيق** ← '
        '**توفير البطارية ← بلا قيود**، وفعّلي **التشغيل التلقائي**.')
step(5, 'في التطبيق افتحي **الإعدادات** واختاري اللغة، وأضيفي **جهة اتصال الطوارئ** (الاسم والرقم)، ثم اضغطي **إرسال رسالة تجريبية** للتأكد.')

# ================================================================== 7
page_break()
h1('الجزء 7: ربط النظارة (Raspberry Pi)')
step(1, 'شغّلي **نقطة الاتصال (Hotspot)** في الهاتف، بنفس الاسم وكلمة السر المسجّلين في الـ Raspberry Pi.')
step(2, 'شغّلي النظارة (البطارية). انتظري حوالي دقيقة حتى يتصل الـ Pi بالهاتف.')
step(3, 'اعرفي عنوان الـ Pi: في الهاتف **الإعدادات ← نقطة الاتصال ← الأجهزة المتصلة** (مثال: `192.168.43.123`).')
step(4, 'في التطبيق: **الإعدادات ← النظارة**، اكتبي العنوان، والمنفذ `8765`، ثم اضغطي **حفظ**.')
step(5, 'يجب أن يقول التطبيق: «النظارة متصلة» ✅')
note('إذا لم يكن برنامج النظارة مثبّتًا على الـ Pi، اتبعي ملف `pi/WIRING.md` وشغّلي `pi/setup.sh` الموجودين في المشروع.')

# ================================================================== 8
page_break()
h1('الجزء 8: حل المشاكل الشائعة')
table([
    ['المشكلة', 'الحل'],
    ['«التطبيق غير متوافق مع هاتفك»', 'لم يُبنَ لـ 32 بت. أعيدي الخطوة 3 من الجزء 3 مع `-PreactNativeArchitectures=armeabi-v7a,arm64-v8a`.'],
    ['`INSTALL_FAILED_USER_RESTRICTED`', 'فعّلي «التثبيت عبر USB» (الجزء 4.2)، أو استعملي الطريقة ب.'],
    ['`INSTALL_FAILED_UPDATE_INCOMPATIBLE`', 'احذفي النسخة القديمة من الهاتف أولًا: `adb uninstall dz.vision.smartglasses` ثم أعيدي التثبيت.'],
    ['`adb devices` لا يُظهر الهاتف', 'غيّري الكابل أو منفذ USB، اختاري «نقل الملفات»، ووافقي على رسالة «السماح بتصحيح USB».'],
    ['خطأ «Filename longer than 260 characters» أثناء البناء', 'المشروع في مسار طويل. انقليه إلى `C:\\sg` (الجزء 2، الخطوة 1).'],
    ['خطأ JAVA_HOME', 'أعيدي أمر JAVA_HOME (الجزء 3، الخطوة 2) في نفس نافذة PowerShell.'],
    ['التطبيق لا يفهم الأوامر الصوتية', 'تأكدي من الإنترنت أو من تحميل حزمة اللغة (الجزء 6، الخطوة 3)، ومن إذن الميكروفون.'],
    ['لا يوجد صوت عربي', 'حمّلي الصوت العربي في «تحويل النص إلى كلام» (الجزء 6، الخطوة 2).'],
    ['«النظارة غير متصلة»', 'تأكدي أن الـ Pi متصل بنقطة اتصال الهاتف، وأن العنوان والمنفذ 8765 صحيحان.'],
], [6, 10.5])
para('**نصيحة أخيرة:** بعد أي تحديث للكود على GitHub، أعيدي فقط: `git pull` ثم الجزء 3 ثم الجزء 5 (الطريقة أ).')

doc.save(sys.argv[1])
print('saved')
