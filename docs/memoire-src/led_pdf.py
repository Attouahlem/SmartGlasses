import sys,subprocess,pathlib
out=pathlib.Path(sys.argv[1]).resolve()
W='#c62828'; G='#2e7d32'; K='#222'; Y='#e08a00'
def T(x,y,s,size=15,fill=K,anchor='middle',w=600,rtl=False):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{w}" direction="{"rtl" if rtl else "ltr"}">{s}</text>'
def line(pts,c=K,w=3): return f'<polyline points="{" ".join(f"{a},{b}" for a,b in pts)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
# ---- 1. electrical diagram
s=[]
def branch(y,gpio,pin,name,col):
    o=[f'<rect x="20" y="{y-24}" width="150" height="48" rx="8" fill="#eef3fb" stroke="#30507a" stroke-width="2"/>',T(95,y-3,gpio,17),T(95,y+16,f'pin {pin}',13,'#555')]
    o.append(line([(170,y),(250,y)],col))
    o.append(f'<rect x="250" y="{y-13}" width="90" height="26" fill="#fff" stroke="{K}" stroke-width="3"/>')
    o.append(T(295,y-22,'220 Ω',16,Y))
    o.append(line([(340,y),(430,y)],col))
    o.append(f'<polygon points="430,{y-20} 430,{y+20} 466,{y}" fill="{"#fffbe0" if pin==11 else "#b9f0bd"}" stroke="{K}" stroke-width="3"/>')
    o.append(line([(466,y-20),(466,y+20)]))
    for dx in (0,14): o.append(line([(446+dx,y-26),(458+dx,y-42)],Y,2)); o.append(f'<polygon points="{453+dx},{y-41} {462+dx},{y-47} {461+dx},{y-36}" fill="{Y}"/>')
    o.append(T(416,y+24,'+',20,W)); o.append(T(482,y+25,'−',20))
    o.append(T(448,y+48,name,15,rtl=True))
    o.append(line([(466,y),(580,y)]))
    return ''.join(o)
s.append(branch(60,'GPIO17',11,'LED أبيض (الليل)',W)); s.append(branch(170,'GPIO27',13,'LED أخضر (الحالة)',G))
s.append(line([(580,60),(580,215)])+'<circle cx="580" cy="170" r="5"/>'+line([(560,215),(600,215)],K,4)+line([(567,223),(593,223)],K,4)+line([(574,231),(586,231)],K,4)+T(640,215,'GND',17)+T(640,234,'pin 39',13,'#555'))
elec=f'<svg viewBox="0 0 700 245">{"".join(s)}</svg>'
# ---- 2. breadboard + header
s=[]; P=24; y0=66
cols={c:95+i*P for i,c in enumerate('fghij')}; ry=lambda r:y0+(r-1)*P
xm=95+5*P+26; xp=xm+P; N=17
s.append(f'<rect x="20" y="{y0-44}" width="{xp-20+26}" height="{N*P+42}" rx="10" fill="#fafafa" stroke="#999" stroke-width="2"/>')
for c,x in cols.items(): s.append(T(x,y0-20,c,13,'#777'))
s.append(T(xm,y0-18,'−',20,'#1a4fb0')+T(xp,y0-18,'+',18,W))
s.append(line([(xm-11,y0-10),(xm-11,ry(N)+10)],'#1a4fb0',1.5)+line([(xp+11,y0-10),(xp+11,ry(N)+10)],W,1.5))
for r in range(1,N+1):
    s.append(T(34,ry(r)+4,r,11,'#777',w=400))
    for x in [*cols.values(),xm,xp]: s.append(f'<rect x="{x-3}" y="{ry(r)-3}" width="6" height="6" fill="#555"/>')
def res(r1,r2):
    x=cols['h']; a,b=ry(r1),ry(r2); m=(a+b)/2; o=[line([(x,a),(x,b)],'#888',3),f'<rect x="{x-9}" y="{m-25}" width="18" height="50" rx="7" fill="#e9cf9c" stroke="#8a6d3b" stroke-width="1.5"/>']
    for dy,c in ((-17,'#d32f2f'),(-7,'#d32f2f'),(3,'#6d3b12'),(16,'#c9a227')): o.append(f'<rect x="{x-9}" y="{m+dy-2.5}" width="18" height="5" fill="{c}"/>')
    return ''.join(o)
def led(r,fill):
    x=cols['g']; m=(ry(r)+ry(r+1))/2
    return line([(x,ry(r)),(x-30,m-6)],'#888',3)+line([(x,ry(r+1)),(x-30,m+6)],'#888',3)+f'<circle cx="{x-38}" cy="{m}" r="15" fill="{fill}" stroke="{K}" stroke-width="2"/>'+T(x-6,ry(r)-7,'+',16,W)+T(x-6,ry(r+1)+16,'−',16)
def dot(x,y,c): return f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>'
hx=470; hy=34; hp=21.5; py=lambda n:hy+((n-1)//2)*hp
s.append(f'<rect x="{hx-16}" y="{hy-16}" width="58" height="{19*hp+32}" rx="6" fill="#1b5e3a"/>')
used={11:W,13:G,39:K}
for n in range(1,41):
    x=hx if n%2 else hx+26; u=used.get(n)
    if n==1: s.append(f'<rect x="{x-7}" y="{py(n)-7}" width="14" height="14" fill="#e0c060"/>')
    else: s.append(f'<circle cx="{x}" cy="{py(n)}" r="{9 if u else 6}" fill="{u or "#e0c060"}" stroke="#fff" stroke-width="{2 if u else 0}"/>')
    s.append(T(x+(-24 if n%2 else 24),py(n)+4-(8 if u else 0),n,13 if u else 9,u or '#888',w=800 if u else 400))
s.append(T(hx+13,hy-22,'Raspberry Pi 4',14))
s.append(T(hx+13,hy+19*hp+34,'USB ↓',13,'#555'))
for n,l in ((11,'GPIO17'),(13,'GPIO27'),(39,'GND')): s.append(T(hx+68,py(n)+5,l,15,used[n],'start',800))
s.append(res(3,7)+res(11,15)+led(7,'#fffde7')+led(15,'#8be38f'))
for r in (8,16): s.append(line([(cols['j'],ry(r)),(xm,ry(r))],K,4)+dot(cols['j'],ry(r),K)+dot(xm,ry(r),K))
s.append(line([(cols['j'],ry(3)),(305,ry(3)),(330,py(11)),(hx-10,py(11))],W,4)+dot(cols['j'],ry(3),W))
s.append(line([(cols['j'],ry(11)),(305,ry(11)),(330,py(13)),(hx-10,py(13))],G,4)+dot(cols['j'],ry(11),G))
s.append(line([(xm,ry(17)),(305,ry(17)),(330,py(39)),(hx-10,py(39))],K,4)+dot(xm,ry(17),K))
board=f'<svg viewBox="0 0 610 {y0+N*P+8}">{"".join(s)}</svg>'
def R(cs): return '<span class="r">'+''.join(f'<i style="background:{c}"></i>' for c in cs)+'</span>'
L=lambda x:f'<bdi dir="ltr">{x}</bdi>'
red,bl,br,ye,vi,gold,org='#d32f2f','#111','#6d3b12','#f4d000','#7b3fb0','#c9a227','#ef7d00'
html=f'''<!doctype html><html lang="ar" dir="rtl"><meta charset="utf8"><title>إضافة LED مع المقاومة</title><style>
@page{{size:A4;margin:13mm 14mm}}*{{box-sizing:border-box}}body{{font:15px/1.65 "Segoe UI",Tahoma,sans-serif;color:#222;margin:0;-webkit-print-color-adjust:exact}}
h1{{font-size:25px;margin:0;color:#1d3b66}}h2{{font-size:18px;margin:14px 0 5px;color:#1d3b66}}p{{margin:4px 0}}svg{{display:block;margin:auto;font-family:"Segoe UI"}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #bbb;padding:5px 9px;text-align:right}}th{{background:#e8eef7}}.w{{background:#fdecea;border:1px solid #e5a39c;border-radius:8px;padding:8px 12px;margin:8px 0}}
.pb{{break-before:page}}h2{{break-after:avoid}}ol{{margin:4px 0;padding-right:24px}}bdi{{white-space:nowrap}}pre{{direction:ltr;text-align:left;background:#f1f3f6;padding:8px 12px;border-radius:6px;margin:5px 0;font:13.5px Consolas}}
.r{{display:inline-flex;direction:ltr;gap:5px;background:#e9cf9c;border-radius:7px;padding:0 9px;height:20px;vertical-align:middle}}.r i{{width:7px;height:20px}}.r i:last-child{{margin-left:8px}}</style>
<h1>إضافة مصباح LED مع مقاومته</h1><p>ملحق لمخطط النظارة الذكية. الأطراف هي نفسها في المخطط الأساسي، ولا يتغير أي سلك آخر.</p>
<div class="w"><b>قبل البدء:</b> افصل كهرباء الـ Raspberry Pi. لا توصل LED بدون مقاومة، فقد يتلف المصباح وطرف الـ Pi.</div>
<h2>1. المخطط الكهربائي</h2><div style="width:84%;margin:auto">{elec}</div>
<p>المقاومة تأتي <b>على التوالي</b> مع المصباح، أي في نفس الخط: طرف GPIO، ثم المقاومة، ثم الساق الطويلة، ثم الساق القصيرة، ثم GND. <b>لكل مصباح مقاومة خاصة به.</b></p>
<h2>2. جدول التوصيل</h2><table><tr><th>المصباح</th><th>من الـ Pi</th><th>المقاومة</th><th>الساق الطويلة (+)</th><th>الساق القصيرة (−)</th></tr>
<tr><td>أبيض: ضوء الليل</td><td>الطرف 11 ({L('GPIO17')})</td><td>{L('220 Ω')}</td><td>إلى المقاومة</td><td>GND، الطرف 39</td></tr>
<tr><td>أخضر: الهاتف متصل</td><td>الطرف 13 ({L('GPIO27')})</td><td>{L('220 Ω')}</td><td>إلى المقاومة</td><td>GND، الطرف 39</td></tr></table>
<p>اخترت الطرف 39 لأنه فارغ في المخططين. كل أطراف GND متصلة ببعضها، لذلك يعطي نفس نتيجة الطرفين 9 و 14 المذكورين في المخطط الأساسي.</p>
<h2>3. هل تصلح مقاومتي؟ اقرأ الألوان</h2><table><tr><th>القيمة</th><th>الألوان (4 حلقات، من اليسار)</th><th>النتيجة</th></tr>
<tr><td>{L('220 Ω')}</td><td>{R([red,red,br,gold])} أحمر، أحمر، بني</td><td>الأفضل</td></tr>
<tr><td>{L('330 Ω')}</td><td>{R([org,org,br,gold])} برتقالي، برتقالي، بني</td><td>جيدة</td></tr>
<tr><td>{L('470 Ω')}</td><td>{R([ye,vi,br,gold])} أصفر، بنفسجي، بني</td><td>جيدة، ضوء أضعف قليلًا</td></tr>
<tr><td>{L('1 kΩ')}</td><td>{R([br,bl,red,gold])} بني، أسود، أحمر</td><td>آمنة، ضوء ضعيف</td></tr>
<tr><td>{L('10 kΩ')}</td><td>{R([br,bl,org,gold])} بني، أسود، برتقالي</td><td>لا تصلح: الضوء يكاد لا يُرى (هذه للـ LDR والـ DHT21)</td></tr></table>
<div class="pb"></div><h2>4. التوصيل على لوحة التجارب</h2><div style="width:88%;margin:auto">{board}</div>
<p>كل صف مرقّم من f إلى j متصل من الداخل. الطرف رقم 1 في الـ Pi هو المربع، ومنفذ USB إلى الأسفل.</p>
<h2>5. الخطوات</h2><ol>
<li>سلك أحمر: من الطرف <b>11</b> إلى الصف <b>3</b>.</li><li>المقاومة الأولى: من الصف <b>3</b> إلى الصف <b>7</b>. ليس لها اتجاه.</li>
<li>LED الأبيض: الساق <b>الطويلة</b> في الصف <b>7</b>، و<b>القصيرة</b> في الصف <b>8</b>.</li><li>سلك قصير: من الصف <b>8</b> إلى خط (−) الأزرق.</li>
<li>كرّر مع LED الأخضر: الطرف <b>13</b> إلى الصف <b>11</b>، المقاومة من <b>11</b> إلى <b>15</b>، الساق الطويلة في <b>15</b>، والقصيرة في <b>16</b>، ثم سلك إلى خط (−).</li>
<li>سلك أسود: من خط (−) إلى الطرف <b>39</b>.</li></ol><p><b>عندك مقاومة واحدة فقط؟</b> ركّب LED الأبيض وحده (الخطوات 1 و 2 و 3 و 4 و 6).</p>
<div class="pb"></div><h2>6. الاختبار</h2><p>راجع الأسلاك، ثم شغّل الـ Pi ونفّذ عليه:</p><pre>cd ~/glasses
venv/bin/python glasses.py --test led</pre><p>يجب أن يومض المصباحان معًا كل نصف ثانية. للإيقاف: {L('Ctrl + C')}.</p>
<h2>7. التشغيل مع النظارة</h2><table><tr><th>التركيب</th><th>الأمر</th></tr><tr><td>التجربة، مع LED ومقاوماته</td><td>{L('venv/bin/python glasses.py --trial --led')}</td></tr><tr><td>المخطط الأساسي الكامل</td><td>{L('venv/bin/python glasses.py')}</td></tr></table>
<p>الخيار {L('--led')} جديد: انسخ أولًا ملف {L('glasses.py')} الجديد إلى الـ Pi. بدونه يبقى المصباح مطفأ في وضع التجربة.</p>
<ul><li><b>الأبيض</b> يضيء وحده في الظلام (بحساس LDR).</li><li><b>الأخضر</b> يضيء عندما يتصل التطبيق بالنظارة.</li></ul>
<h2>8. إذا لم يضئ المصباح</h2><table><tr><th>المشكلة</th><th>الحل</th></tr><tr><td>لا يضيء أبدًا</td><td>اعكس ساقي LED: الطويلة يجب أن تكون جهة المقاومة. الساق القصيرة تكون أيضًا جهة الحافة المسطّحة للمصباح.</td></tr>
<tr><td>ما زال مطفأ</td><td>تأكد من الطرف 11 أو 13 (عُدّ من المربع، الصف الفردي)، ومن سلك GND.</td></tr><tr><td>الضوء ضعيف</td><td>المقاومة كبيرة: استعمل {L('220 Ω')}. الأبيض أضعف من الأخضر عادةً لأن الـ Pi يعطي {L('3.3V')} فقط.</td></tr>
<tr><td>يعمل في الاختبار ولا يعمل مع {L('--trial')}</td><td>أضف {L('--led')} إلى الأمر.</td></tr></table>
<div class="w"><b>للسلامة:</b> لا توصل المصباح بطرف {L('5V')}، ولا تستعمل هذه الطريقة لمصباح قوي ({L('1W')} أو أكثر) أو شريط LED: هذه تحتاج ترانزستور.</div></html>'''
h=pathlib.Path(__file__).with_suffix('.html'); h.write_text(html,encoding='utf8')
out.unlink(missing_ok=True)
subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless','--disable-gpu','--no-pdf-header-footer',f'--user-data-dir={h.parent/"prof"}',f'--print-to-pdf={out}',h.as_uri()],check=True,capture_output=True)
import time
for _ in range(150):
    if out.exists() and out.read_bytes()[-8:].strip().endswith(b'%%EOF'): break
    time.sleep(.2)
import pymupdf
d=pymupdf.open(out); print(len(d))
for i,p in enumerate(d): p.get_pixmap(dpi=85).save(h.parent/f'p{i+1}.png')
