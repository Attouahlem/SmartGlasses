Q = [500, 1500, 2000, 2500, 3000]
cols = ['T', 'U', 'V', 'W', 'X']
L = []
a = L.append
a("param([string]$In,[string]$Out)")
a("$xl=New-Object -ComObject Excel.Application; $xl.DisplayAlerts=$false; $xl.AutomationSecurity=3")
a("try {")
a("$wb=$xl.Workbooks.Open($In,0,$false)")
a("function S($i){ return $wb.Worksheets.Item($i) }")
# A.2 Chiffre d'affaires (sheet 5)
a("$s=S 5")
a("$s.Range('E22').Value2='Maintenance et réparation des lunettes'")
for c, v in zip(cols, [25, 100, 200, 325, 475]):
    a(f"$s.Range('{c}24').Value2={v}; $s.Range('{c}26').Value2=5000")
a("$s.Range('E31').Value2='Abonnement annuel mises à jour premium'")
for c, v in zip(cols, [50, 200, 400, 650, 950]):
    a(f"$s.Range('{c}33').Value2={v}; $s.Range('{c}35').Value2=3000")
# A.3 Achats directs (sheet 6)
a("$s=S 6")
rows = list(range(13, 158, 9)) + [166]
a("$s.Range('E121').Value2='PCB + composants passifs (résistances, LED)'")
a("$s.Range('E166').Value2='Capteur DHT21 (température / humidité)'; $s.Range('E168').Value2=1; $s.Range('E170').Value2=1200; $s.Range('E172').Value2=1200; $s.Range('T170').Value2=1200")
a("$s.Range('W151').ClearContents()")
for r in rows:
    q, p, t = r + 2, r + 4, r + 6
    mult = 2 if r == 31 else 1  # two vibration motors (left / right)
    for k, c in enumerate(cols):
        a(f"$s.Range('{c}{q}').Value2={Q[k] * mult}")
        if k > 0:
            a(f"$s.Range('{c}{p}').Formula='=ROUND(T{p}*1.05^{k},-1)'")
        a(f"$s.Range('{c}{t}').Formula='=+{c}{p}*{c}{q}'")
subs = [r + 6 for r in rows]
for c in cols:
    f = '=' + '+'.join(f'{c}{x}' for x in subs)
    a(f"$s.Range('{c}337').Formula='{f}'")
for i, c in enumerate(cols[1:], 1):
    pc = cols[i - 1]
    a(f"$s.Range('{c}338').Formula='=IFERROR(({c}337-{pc}337)/{pc}337,\"-\")'")
# A.4 Masse salariale (sheet 7)
a("$s=S 7")
a("$s.Range('B9').Value2='Agent de sécurité'; $s.Range('C9').Value2=25000")
a("$s.Range('C10').Value2=70000; $s.Range('C11').Value2=70000; $s.Range('C12').Value2=25000")
a("foreach($r in 9..12){ $s.Range(\"D$r\").Value2=0 }")
a("$s.Range('E8:F8').Copy($s.Range('E9:F13')) | Out-Null")
a("$s.Range('H8:K8').Copy($s.Range('H9:K13')) | Out-Null")
a("$s.Range('S8:W8').Copy($s.Range('S9:W13')) | Out-Null")
a("$s.Range('B13').Value2=\"Technicien d'assemblage\"; $s.Range('C13').Value2=40000; $s.Range('D13').Value2=0")
for c, v in zip(['L', 'M', 'N', 'O', 'P', 'Q'], [0, 1, 2, 2, 3, 3]):
    a(f"$s.Range('{c}13').Value2={v}")
# A.5 Charges externes (sheet 8)
a("$s=S 8")
a("$s.Range('G22').Value2=132000; $s.Range('H22').Value2=156000")
for c, v in zip(['E', 'F', 'G', 'H'], [150000, 200000, 250000, 300000]):
    a(f"$s.Range('{c}17').Value2={v}")
for c in ['D', 'E', 'F', 'G', 'H']:
    a(f"$s.Range('{c}20').Value2=120000")
# IBS: 19 %, startup label exemption for the first 4 years
a("$s=S 18; $s.Range('D111').Value2=0.19")
a("$s.Range('A48:K57').ClearContents()")
# Synthese: all components
a("$s=S 15; $s.Range('G41').Formula=\"='A.3. Achats directs'!T337\"; $s.Range('D41').Value2='Sous-Total (03) - tous les composants'")
a("$xl.CalculateFull()")
a("$p=S 11; foreach($r in 12,13,14,15,16,17,18,20,23,24){ $line=$p.Range(\"B$r\").Text; foreach($c in 'D','E','F','G','H'){ $line+=' | '+[math]::Round($p.Range(\"$c$r\").Value2) }; $line }")
a("$t=S 12; foreach($r in 18,21,27,30){ $line=$t.Range(\"B$r\").Text; foreach($c in 'C','D','E','F','G'){ $line+=' | '+[math]::Round($t.Range(\"$c$r\").Value2) }; $line }")
a("$m=S 7; 'MASSE: '+$m.Range('S18').Value2+' / '+$m.Range('W18').Value2+'  K12='+$m.Range('K12').Value2")
a("'BILAN CHECK: '+(S 14).Range('C23').Value2+' '+(S 14).Range('G23').Value2")
a("$wb.SaveAs($Out, 51)")
a("$wb.Close($false)")
a("} finally { $xl.Quit() }")
open('fix_bp.ps1', 'w', encoding='utf-8-sig').write('\n'.join(L))
print('ok', len(L))
