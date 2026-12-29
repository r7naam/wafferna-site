#!/usr/bin/env python3
"""The three compensation calculators: delayed flight, car stuck at the agency, power cut.

Limits and amounts are the ones in the official texts (the sources are listed on each page). Every script starts with
calc(), which knows nothing about the page, between the /*calc*/ and /*end*/ marks: tools/test_compensation.py takes
that text out of the built pages and runs it on the authorities' own examples.
Used by build_compensation_pages.py (car, power) and build_video_pages.py (flight, under the video).

SDR: the flight amounts are set in SDRs. Update the rate and its date about once a month from
https://www.imf.org/external/np/fin/data/rms_sdrv.aspx (US dollars per SDR x 3.75), then rebuild the video pages.
"""
import html

SDR, SDR_AR = 4.98, "28 ديسمبر 2026"  # 1.327720 dollars x 3.75
E = lambda s: html.escape(s, quote=True)

# ------------------------------------------------------------------------------------------------ shared pieces
CSS_FORM = """
.cf{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;display:grid;gap:14px 16px;margin-top:12px}
.cf>*{min-width:0}.cf [hidden]{display:none!important}
.cf label,.cf legend{display:block;font-weight:700;font-size:16.5px;margin-bottom:4px}
.cf input[type=text],.cf select{width:100%;min-height:50px;font:inherit;padding:6px 12px;border:1px solid #7F9A6B;border-radius:12px;background:#fff;color:var(--ink)}
.cf select{-webkit-appearance:none;appearance:none;padding-inline-end:42px;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='none' stroke='%231F6B4A' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m3 5.5 5 5 5-5'/%3E%3C/svg%3E") 14px 50%/16px no-repeat}
.cf :is(input,select):focus-visible{outline:3px solid var(--gold);outline-offset:1px}
.cf fieldset{border:0;display:grid;grid-template-columns:1fr 1fr;gap:10px}.cf legend{padding:0;margin-bottom:8px}
.cf .op{display:flex;align-items:center;gap:10px;min-height:54px;margin:0;padding:6px 14px;border:2px solid var(--line);border-radius:14px;background:#fff;cursor:pointer;line-height:1.5}
.cf .op input{width:22px;height:22px;flex:none;accent-color:var(--accent-d);margin:0}
.cf .op:has(:checked){border-color:var(--accent);background:#E6EFCF}
.cf .op small{display:block;font-weight:400;font-size:14.5px;color:var(--muted)}
.pr{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.ht{margin-top:12px;background:#DCE8C3;border-radius:14px;padding:12px 16px;font-size:16.5px;line-height:1.8}.ht:empty{display:none}
.ht button{font:inherit;font-weight:700;color:var(--accent-d);background:none;border:0;padding:10px 0;min-height:48px;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.mg{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:0 18px;margin-top:12px}
.mg summary{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:56px;font-weight:800;cursor:pointer;list-style:none}
.mg summary::-webkit-details-marker{display:none}.mg summary::after{content:"+";font-size:26px;color:var(--accent-d)}.mg[open] summary::after{content:"−"}
.mg summary:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:8px}
.mg .tx{white-space:pre-wrap;overflow-wrap:anywhere;margin:0;line-height:1.95}
.mg button{font:inherit;font-weight:800;font-size:18px;width:100%;min-height:54px;margin:14px 0 18px;border:0;border-radius:14px;background:var(--accent-d);color:#fff;cursor:pointer}
.mg button:hover{background:var(--accent)}.mg button:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
@media(min-width:640px){.cf{grid-template-columns:1fr 1fr;padding:22px}.cf .w2{grid-column:1/-1}}
.cf .c3{grid-template-columns:repeat(3,1fr);gap:8px}
@media(max-width:639px){.cf .c3 .op{flex-direction:column;justify-content:flex-start;text-align:center;gap:6px;padding:10px 4px}}
"""

# number typed with Arabic or Latin digits, amount with commas, "3 أيام / يوم", copy button; shared by the three scripts
JS_SHARED = r"""
var d=document,g=function(i){return d.getElementById(i)};
function num(i){return parseFloat(g(i).value.replace(/[٠-٩]/g,function(c){return c.charCodeAt(0)-1632}).replace(/٫/g,'.').replace(/[^\d.]/g,''))||0}
function fmt(x,p){return x.toLocaleString('en-US',{maximumFractionDigits:p||0})}
function many(n,w){var m=n%100;return n===1?w[0]:n===2?w[1]:n+' '+(m>2&&m<11?w[2]:w[0])}
function show(i,on){g(i).hidden=!on}
function rows(el,list){el.textContent='';list.forEach(function(r){var b=d.createElement('div'),t=d.createElement('dt'),v=d.createElement('dd');t.textContent=r[0];v.textContent=r[1];b.append(t,v);el.append(b)})}
var later;function say(t){clearTimeout(later);later=setTimeout(function(){g('say').textContent=t},700)}
g('cp').addEventListener('click',function(){var b=this,t=g('tx').textContent;function ok(){b.textContent='تم النسخ ✓';g('say').textContent='تم نسخ الرسالة';setTimeout(function(){b.textContent='انسخ الرسالة'},2200)}
function old(){var a=d.createElement('textarea');a.value=t;a.style.cssText='position:fixed;top:0;opacity:0';d.body.appendChild(a);a.select();try{d.execCommand('copy');ok()}catch(z){}a.remove()}
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,old);else old()});
"""


def options(items, chosen=None):
    return "".join(f'<option value="{v}"{" selected" if v == chosen else ""}>{E(t)}</option>' for v, t in items)


def yes_no(name, yes, no, chosen="0"):
    return "".join(f'<label class="op"><input type="radio" name="{name}" value="{v}"{" checked" if v == chosen else ""}> {E(t)}</label>'
                   for v, t in (("1", yes), ("0", no)))


def dl(rows):
    return "".join(f"<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>" for a, b in rows)


def message(title, text):
    return (f'<details class="mg" id="mg"><summary>{E(title)}</summary><p class="tx" id="tx">{E(text)}</p>'
            '<button type="button" id="cp">انسخ الرسالة</button></details>\n  <p class="sr" id="say" role="status"></p>')


# ---------------------------------------------------------------------------------------------- delayed flight
CSS_FLIGHT = CSS_FORM + """
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.bp{--st:150px;margin-top:14px;filter:drop-shadow(0 10px 14px rgb(32 54 42/.16))}
.bp>div{border-radius:18px;overflow:hidden;background:#fff;display:grid;grid-template-rows:1fr var(--st);--h:radial-gradient(circle 12px at 0 calc(100% - var(--st)),#0000 97%,#000),radial-gradient(circle 12px at 100% calc(100% - var(--st)),#0000 97%,#000);-webkit-mask:var(--h);-webkit-mask-composite:source-in;mask:var(--h);mask-composite:intersect}
.bp-m{padding:0 20px 14px}
.bp-r{margin:0 -20px;padding:12px 20px;background:var(--accent);color:#fff;display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:14px;font-weight:800;font-size:19px;line-height:1.5}
.bp-r small{display:block;font-weight:500;font-size:14px}
.bp-r i{height:26px;background:linear-gradient(#fff,#fff) 50%/100% 2px no-repeat;-webkit-mask:repeating-linear-gradient(90deg,#000 0 7px,#0000 7px 13px);mask:repeating-linear-gradient(90deg,#000 0 7px,#0000 7px 13px);align-self:center}
.bp-r span:nth-of-type(2){display:flex;align-items:center;gap:10px}
.bp-r svg{width:30px;height:30px;fill:#FFE58F}
.bp dl{margin:6px 0 0}.bp dl div{display:flex;justify-content:space-between;gap:14px;padding:10px 0;border-bottom:1px solid var(--line)}.bp dl div:last-child{border:0}
.bp dt{font-weight:500}.bp dd{margin:0;font-weight:800;white-space:nowrap}
.bp-s{margin:0;background:#FFE58F;border-top:3px dashed #fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;line-height:1.35}
.bp-s b{font-size:54px;font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums}
.bp-s span{font-weight:700}
@media(min-width:640px){.bp{--st:230px}.bp>div{min-height:190px;grid-template:1fr/1fr var(--st);--h:radial-gradient(circle 12px at var(--st) 0,#0000 97%,#000),radial-gradient(circle 12px at var(--st) 100%,#0000 97%,#000)}.bp-s{border-top:0;border-inline-start:3px dashed #fff}}
"""

JS_FLIGHT = r"""
(function(){
/*calc*/
function U(c){var m=c%100;return c.toLocaleString('en-US')+(m>2&&m<11?' وحدات':' وحدة')}
function calc(o){
var r={units:0,money:0,most:o.k==='x'&&!!o.y,rows:[]},n=o.n||1,p=o.p||0;
function unit(t,c,x){r.units+=c*x;r.rows.push([t,U(c)+(x>1?' × '+x:'')])}
function cash(t,c){r.money+=c;r.rows.push([t,Math.round(c).toLocaleString('en-US')+' ريال'])}
function late(){if(o.h)unit(o.h>2?'تأخير أكثر من 6 ساعات':'تأخير من 3 إلى 6 ساعات',o.h>2?150:50,n);
[['مرطبات ما قدّموها',10],['وجبة ما قدّموها',30],['فندق ومواصلات ما قدّموها',100]].forEach(function(c,i){if(o.c&&o.c[i])unit(c[0],c[1],n)})}
function back(pct){cash('استرداد التذكرة',p);if(pct)cash('تعويض '+pct+'% من قيمتها',p*pct/100)}
if(o.k==='d'||(o.k==='c'||o.k==='b')&&o.a)late();
else if(o.k==='c')back([150,75,50,0][o.w]);
else if(o.k==='b'||o.k==='g'&&!o.a)back(200);
else if(o.k==='g'){cash('فرق السعر بين الدرجتين',p);cash('تعويض 50% من الفرق',p/2)}
else if(o.k==='l')unit(o.d>21?'شنطة ما وصلت خلال 21 يوم':'شنطة تأخرت',o.d>21?1288:Math.min(1288,148+60*(Math.max(1,o.d)-1)),1);
else if(o.k==='x')unit(o.y?'شنطة تلفت، الحد الأعلى':'شنطة ضاعت',1288,1);
else unit('توقف ما كان في الحجز',100,n*(o.q||1));
r.sar=Math.round(r.units*__SDR__+r.money);
return r}
/*end*/
__SHARED__
var f=g('cf'),L=['أقل من 3 ساعات','من 3 إلى 6 ساعات','من 3 إلى 6 ساعات','أكثر من 6 ساعات'],B=['في آخر 24 ساعة قبلها','قبلها بأقل من 14 يوم','قبلها بأقل من 60 يوم','قبلها بأكثر من 60 يوم'];
function run(){
var k=g('fk').value,a=f.elements.fa.value==='1',alt=k==='c'||k==='b',late=k==='d'||alt&&a,c=[].map.call(f.querySelectorAll('[name=fc]'),function(x){return x.checked}),
o={k:k,a:a,h:+g('fh').value,c:c,w:+g('fw').value,p:num('fp'),n:Math.min(20,Math.max(1,Math.floor(num('fn')))),d:Math.max(1,Math.floor(num('fd'))),y:f.elements.fy.value==='1',q:Math.min(9,Math.max(1,Math.floor(num('fq'))))},r,t,s,m;
show('w-a',alt||k==='g');show('w-h',late);show('w-n',late||k==='s');show('w-c',late);show('w-w',k==='c'&&!a);show('w-p',alt&&!a||k==='g');show('w-d',k==='l');show('w-y',k==='x');show('w-q',k==='s');
g('l-a').textContent=k==='g'?'سافرت بالدرجة الأقل؟':'قبلت رحلة بديلة؟';g('l-h').textContent=k==='d'?'كم تأخر وصولك؟':'كم الفرق بين وصول الرحلتين؟';g('l-p').textContent=k==='g'&&a?'فرق السعر بين الدرجتين (ريال)':'قيمة التذكرة اللي ما استخدمتها (ريال)';
r=calc(o);rows(g('fr'),r.rows.length?r.rows:[['التعويض بالفلوس','ما فيه']]);
g('fa1').textContent=r.most?'لك لين':r.units?'لك حوالي':'لك';g('fa2').textContent=fmt(r.sar);
t=k==='d'&&!o.h?'التعويض بالفلوس يبدأ من 3 ساعات تأخير في الوصول. ولو تأخر الإقلاع أكثر من ساعتين، تقدر تلغي وتسترد التذكرة كاملة.'
:late?(k==='c'?'لما تقبل الرحلة البديلة يسقط تعويض الإلغاء، والفرق بين الرحلتين ينحسب تأخير.':k==='b'?'لما تقبل الرحلة الثانية، الفرق بين الرحلتين ينحسب تأخير.':o.h>1?'فوق 5 ساعات تقدر تعتبرها ملغاة وما تسافر عليها، وتسترد التذكرة ومعها تعويض الإلغاء. ':'التعويض على وقت وصولك مقارنة بالحجز، وشركة الطيران لازم تدفع خلال 15 يوم.')
:k==='c'?(o.w===3?'اللائحة تعطيك التذكرة كاملة مع رسوم المقعد والشنط، والتعويض فوقها يبدأ إذا بلّغوك قبل الرحلة بـ60 يوم أو أقل.':'مع التذكرة ترجع لك رسوم المقعد والشنط. وإذا كانت بسعر عرض، التعويض ينحسب على أعلى سعر لدرجتك، يعني ممكن يزيد.')
:k==='b'?'لو وفّروا لك رحلة ثانية خلال ساعتين من موعدك، يسقط هالتعويض.'
:k==='g'?(a?'فرق السعر ينحسب على أقل سعر للدرجة اللي نزّلوك لها.':'هذا إذا رفضت تنزل للدرجة الأقل وألغيت السفر.')
:k==='l'?'إذا ما وصلت خلال 21 يوم تقدر تعتبرها ضايعة، وتعويضها 1,288 وحدة.'
:k==='x'?(o.y?'هذا الحد الأعلى، والمبلغ على قد الضرر.':'فيها شي ثمين؟ يزيد التعويض إذا أفصحت عن قيمته قبل ما تسلّم الشنطة.')
:'يُستثنى التوقف للأمن والسلامة أو لحالة طارئة، بتقرير معتمد من الهيئة.';
g('ft').textContent=t;
if(k==='d'&&o.h>1){m=d.createElement('button');m.type='button';m.textContent='احسبها كأنها ملغاة';m.onclick=function(){g('fk').value='c';g('fw').value='0';f.elements.fa.value='0';run();g('fk').focus()};g('ft').append(m)}
s='رحلتي رقم [رقم الرحلة] بتاريخ [التاريخ]، ورقم الحجز [رقم الحجز]';
if(late){m=(k==='c'?s+' انلغت، والبديلة وصلت بعدها بفرق ':k==='b'?s+' رفضتوا تركّبوني فيها، والبديلة وصلت بعدها بفرق ':s+' وصلت متأخرة ')+L[o.h]+(k==='d'?' عن الوقت المكتوب في الحجز.':'.')+(o.h?' أطلب التعويض حسب المادة 10 من لائحة حماية حقوق المسافرين: '+(o.h>2?150:50)+' وحدة حقوق سحب خاصة لكل مسافر.':'');
if(c.indexOf(true)>-1)m+=' وما وفّرتوا '+['المرطبات','الوجبة','الفندق والمواصلات'].filter(function(x,i){return c[i]}).join(' و')+'، وتعويضها حسب المادة 17: '+U([10,30,100].reduce(function(x,y,i){return x+(c[i]?y:0)},0))+' لكل مسافر.';
m+=' عدد المسافرين: '+o.n+'.'}
else m=k==='c'?s+' انلغت، وبلّغتوني '+B[o.w]+'. أطلب استرداد التذكرة كاملة مع رسوم المقعد والشنط'+(o.w<3?'، وتعويض '+[150,75,50][o.w]+'% من قيمتها':'')+' حسب المادة 12 من لائحة حماية حقوق المسافرين.'
:k==='b'?s+' رفضتوا تركّبوني فيها بسبب الحجز الزايد. أطلب استرداد التذكرة وتعويض 200% من قيمتها حسب المادة 13 من لائحة حماية حقوق المسافرين.'
:k==='g'?s+' نزّلتوا درجتي فيها. أطلب '+(a?'فرق السعر وتعويض 50% منه':'استرداد التذكرة وتعويض 200% من قيمتها')+' حسب المادة 14 من لائحة حماية حقوق المسافرين.'
:k==='l'?'شنطتي تأخرت '+many(o.d,['يوم','يومين','أيام'])+'. '+s+'. أطلب '+U(r.units)+' حقوق سحب خاصة حسب المادة 15 من لائحة حماية حقوق المسافرين.'
:k==='x'?'شنطتي '+(o.y?'تلفت':'ضاعت')+'. '+s+'. أطلب التعويض حسب المادة 15 من لائحة حماية حقوق المسافرين'+(o.y?'، وحدّه الأعلى ':': ')+'1,288 وحدة حقوق سحب خاصة.'
:s+' توقفت في مطار ما كان مكتوب في الحجز. أطلب 100 وحدة حقوق سحب خاصة عن كل توقف لكل مسافر حسب المادة 16 من لائحة حماية حقوق المسافرين. عدد المسافرين: '+o.n+'، وعدد مرات التوقف: '+o.q+'.';
g('tx').textContent=m+'\nأرجو تحويل المبلغ خلال 15 يوم حسب المادة 21.';show('mg',r.sar>0);
say((r.sar?g('fa1').textContent+' '+fmt(r.sar)+' ريال':'ما فيه تعويض بالفلوس'))}
f.addEventListener('submit',function(e){e.preventDefault()});
f.addEventListener('input',function(e){if(e.target.id==='fk')f.elements.fa.value=e.target.value==='g'?'1':'0';run()});
run()})()
"""


def flight_html():
    plane = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M1.5 9.8 4 9.2l2 1.7 4.4-1.2L6 3.6l2.5-.7 7.2 5.4 4.3-1.2'
             'c1.2-.3 2.4.3 2.7 1.3.3 1-.5 2.1-1.7 2.4L5 15.2 1.5 9.8zM4 18.6h16v1.8H4z"/></svg>')
    care = "".join(f'<label class="op"><input type="checkbox" name="fc" value="{i}"><span>{a}<small>{b}</small></span></label>' for i, (a, b) in enumerate([
        ("مرطبات", "من أول ساعة"), ("وجبة", "فوق 3 ساعات"), ("فندق ومواصلات", "فوق 6 ساعات")]))
    text = ("رحلتي رقم [رقم الرحلة] بتاريخ [التاريخ]، ورقم الحجز [رقم الحجز] وصلت متأخرة من 3 إلى 6 ساعات عن الوقت المكتوب في الحجز. أطلب التعويض "
            "حسب المادة 10 من لائحة حماية حقوق المسافرين: 50 وحدة حقوق سحب خاصة لكل مسافر. عدد المسافرين: 1.\nأرجو تحويل المبلغ خلال 15 يوم حسب المادة 21.")
    return f'''  <section id="calc" aria-labelledby="calc-h">
  <h2 id="calc-h">احسب تعويض رحلتك</h2>
  <p>اختر وش صار، ويطلع لك المبلغ ومعه رسالة جاهزة ترسلها لشركة الطيران.</p>
  <form class="cf" id="cf" autocomplete="off">
    <div class="w2"><label for="fk">وش صار؟</label><select id="fk">{options([("d", "الرحلة تأخرت"), ("c", "الرحلة انلغت"), ("b", "ما ركّبوني لأن الطيارة ممتلئة"), ("g", "نزّلوني لدرجة أقل"), ("l", "شنطتي تأخرت"), ("x", "شنطتي ضاعت أو تلفت"), ("s", "وقفت الطيارة في مطار ما كان في الحجز")])}</select></div>
    <fieldset class="w2" id="w-a" hidden><legend id="l-a">قبلت رحلة بديلة؟</legend>{yes_no("fa", "نعم", "لا")}</fieldset>
    <div id="w-h"><label for="fh" id="l-h">كم تأخر وصولك؟</label><select id="fh">{options([("0", "أقل من 3 ساعات"), ("1", "من 3 إلى 5 ساعات"), ("2", "أكثر من 5 ساعات إلى 6"), ("3", "أكثر من 6 ساعات")], "1")}</select></div>
    <div id="w-n"><label for="fn">كم مسافر؟</label><input id="fn" type="text" inputmode="numeric" maxlength="2" value="1"></div>
    <fieldset class="w2 c3" id="w-c"><legend>وش ما قدّموا لك في المطار؟</legend>{care}</fieldset>
    <div id="w-w" hidden><label for="fw">متى بلّغوك بالإلغاء؟</label><select id="fw">{options([("0", "في آخر 24 ساعة"), ("1", "من يوم إلى 14 يوم قبلها"), ("2", "من 14 إلى 60 يوم قبلها"), ("3", "قبلها بأكثر من 60 يوم")])}</select></div>
    <div id="w-p" hidden><label for="fp" id="l-p">قيمة التذكرة اللي ما استخدمتها (ريال)</label><input id="fp" type="text" inputmode="decimal" maxlength="9" value="500"></div>
    <div id="w-d" hidden><label for="fd">كم يوم تأخرت الشنطة؟</label><input id="fd" type="text" inputmode="numeric" maxlength="3" value="2"></div>
    <fieldset class="w2" id="w-y" hidden><legend>وش صار للشنطة؟</legend>{yes_no("fy", "تلفت أو انكسرت", "ضاعت")}</fieldset>
    <div id="w-q" hidden><label for="fq">كم مرة وقفت زيادة؟</label><input id="fq" type="text" inputmode="numeric" maxlength="1" value="1"></div>
  </form>
  <div class="bp"><div><div class="bp-m"><p class="bp-r"><span><small>من</small>شركة الطيران</span><i aria-hidden="true"></i><span>{plane}<span><small>إلى</small>حسابك</span></span></p>
  <dl id="fr">{dl([("تأخير من 3 إلى 6 ساعات", "50 وحدة")])}</dl></div>
  <p class="bp-s"><span id="fa1">لك حوالي</span><b id="fa2">{round(50 * SDR)}</b><span>ريال</span></p></div></div>
  <p class="ht" id="ft">التعويض على وقت وصولك مقارنة بالحجز، وشركة الطيران لازم تدفع خلال 15 يوم.</p>
  {message("رسالة جاهزة لشركة الطيران", text)}
  <p class="note">الوحدة في اللائحة هي «وحدة حقوق السحب الخاصة»، وكانت {SDR} ريال يوم {SDR_AR} حسب <a href="https://www.imf.org/external/np/fin/data/rms_sdrv.aspx" target="_blank" rel="noopener">صندوق النقد الدولي</a>، وتتغير كل يوم. وما فيه تعويض إذا كان السبب قوة قاهرة بتقرير معتمد من الهيئة.</p>
  </section>
'''


# ------------------------------------------------------------------------------------- car stuck at the agency
CSS_CAR = """
.pt{margin:14px auto 0;max-width:520px;direction:ltr;display:grid;grid-template-columns:1fr minmax(0,.62fr) 58px;background:#fff;border:4px solid var(--accent);border-radius:16px;box-shadow:0 10px 20px -12px rgb(32 54 42/.45);overflow:hidden;position:relative;z-index:1}
.pt>div{display:grid;grid-template-rows:1fr 1fr;border-right:3px solid var(--accent);text-align:center}
.pt span,.pt b{display:grid;place-items:center;height:72px;font-weight:800;line-height:1;font-variant-numeric:tabular-nums}
.pt b{border-top:3px solid var(--accent)}
.pt .n span,.pt .n b{font-size:clamp(34px,11vw,54px)}.pt .n.lg span,.pt .n.lg b{font-size:clamp(26px,8vw,42px)}
.pt .l span,.pt .l b{font-size:clamp(20px,6vw,28px)}
.pt i{display:grid;place-items:center;font-style:normal}.pt img{width:40px;height:auto}
.tot{max-width:520px;margin:-6px auto 0;background:#FFE58F;border-radius:0 0 16px 16px;padding:18px 18px 12px;text-align:center;font-weight:700;font-size:18px}
.tot b{font-size:26px;font-weight:800}
"""

JS_CAR = r"""
(function(){
/*calc*/
function calc(o){var g={w:0,c:0,r:14,l:0,s:7}[o.k],x=Math.max(0,Math.floor(o.d)-g),y=o.v/400;return{day:y,days:x,sum:y*x}}
/*end*/
__SHARED__
var f=g('cf'),D=['يوم','يومين','أيام'],
N={w:['كم يوم وهي واقفة؟','ينحسب لك كل يوم ما قدرت تستخدم فيه السيارة. والضمان ما يشمل الحوادث ولا سوء الاستعمال.','بسبب عيب مشمول بالضمان'],
c:['كم يوم من يوم طلبت القطعة؟','القطع اللي يطلبها الناس باستمرار لازم تكون متوفرة عند الوكيل دايم، فالأيام تنحسب من يوم طلبتها.','لأن القطعة ما هي متوفرة عندكم'],
r:['كم يوم من يوم طلبت القطعة؟','للوكيل 14 يوم يوفر فيها القطعة النادرة، والأيام اللي بعدها لك. والقطعة اللي تنصنع لك خصيصاً مدتها حسب اتفاقكم المكتوب.','لأن القطعة تأخرت أكثر من 14 يوم'],
l:['كم يوم مر بعد الموعد؟','الموعد ينكتب في ورقة عليها توقيعك وتوقيع الوكالة، وكل يوم بعده ينحسب لك.','لأن موعد التسليم المكتوب فات'],
s:['كم يوم من يوم طلبت الموعد؟','إذا كانت الصيانة ما يسويها إلا الوكيل، لازم يبدأ خلال 7 أيام من طلبك، والأيام اللي بعدها لك.','لأنكم ما بديتوا الصيانة خلال 7 أيام']};
function run(){var k=g('ck').value,v=Math.min(9999999,num('cv')),r=calc({k:k,d:Math.min(3650,num('cd')),v:v}),day=fmt(r.day,r.day<100?2:0);
g('l-d').textContent=N[k][0];g('ft').textContent=N[k][1];
g('pn').textContent=day;g('pa').textContent=day.replace(/\d/g,function(c){return String.fromCharCode(1632+ +c)}).replace(/\./g,'٫').replace(/,/g,'٬');g('pp').className='n'+(day.length>4?' lg':'');
g('td').textContent=!v?'اكتب سعر السيارة عشان نحسب':r.days?many(r.days,D):'ما فيه أيام تنحسب للحين';g('ts').textContent=v&&r.days?fmt(r.sum)+' ريال':'';show('mg',v&&r.days);
g('tx').textContent='سيارتي [الموديل ورقم اللوحة] عندكم من تاريخ [التاريخ]، وما أقدر أستخدمها '+N[k][2]+'.\nأطلب سيارة بديلة من نفس الفئة، أو '+day+' ريال عن كل يوم (سعر السيارة وقت الشراء ÷ 400)، حسب المادة 21 من أحكام تقديم الصيانة وتوفير قطع الغيار وضمان جودة الصنع.\nأرجو الرد كتابة، ورقم الشكوى عندكم.';
say(!v?'اكتب سعر السيارة':day+' ريال باليوم'+(r.days?'، والمجموع '+fmt(r.sum)+' ريال':''))}
f.addEventListener('submit',function(e){e.preventDefault()});f.addEventListener('input',run);run()})()
"""

CAR_CASES = [("w", "فيها عيب، وهي تحت الضمان"), ("c", "تنتظر قطعة يطلبها الناس دايم"), ("r", "تنتظر قطعة نادرة"),
             ("l", "فات موعد التسليم المكتوب"), ("s", "طلبت موعد صيانة وما بدوا")]


def car_html():
    text = ("سيارتي [الموديل ورقم اللوحة] عندكم من تاريخ [التاريخ]، وما أقدر أستخدمها بسبب عيب مشمول بالضمان.\nأطلب سيارة بديلة من نفس الفئة، أو 250 ريال "
            "عن كل يوم (سعر السيارة وقت الشراء ÷ 400)، حسب المادة 21 من أحكام تقديم الصيانة وتوفير قطع الغيار وضمان جودة الصنع.\nأرجو الرد كتابة، ورقم الشكوى عندكم.")
    return f'''  <form class="cf" id="cf" autocomplete="off">
    <div class="w2"><label for="ck">ليش السيارة واقفة؟</label><select id="ck">{options(CAR_CASES)}</select></div>
    <div><label for="cv">سعر السيارة يوم اشتريتها (ريال)</label><input id="cv" type="text" inputmode="decimal" maxlength="10" value="100000"></div>
    <div><label for="cd" id="l-d">كم يوم وهي واقفة؟</label><input id="cd" type="text" inputmode="numeric" maxlength="4" value="10"></div>
  </form>
  <div class="pt" aria-hidden="true"><div class="n" id="pp"><span id="pa">٢٥٠</span><b id="pn">250</b></div><div class="l"><span>ريال</span><b>باليوم</b></div><i><img src="/logo-mark.svg?v=2" alt="" width="59" height="38"></i></div>
  <p class="tot"><span id="td">10 أيام</span> <b id="ts">2,500 ريال</b></p>
  <p class="ht" id="ft">ينحسب لك كل يوم ما قدرت تستخدم فيه السيارة. والضمان ما يشمل الحوادث ولا سوء الاستعمال.</p>
  {message("رسالة جاهزة للوكالة", text)}'''


# --------------------------------------------------------------------------------------------------- power cut
CSS_POWER = """
.mt{margin-top:14px;background:#fff;border:4px solid var(--accent);border-radius:22px;padding:18px 18px 12px;box-shadow:0 10px 20px -12px rgb(32 54 42/.45)}
.mt-t{display:flex;align-items:center;justify-content:center;gap:12px;margin:0}
.mt-d{direction:ltr;display:flex;gap:5px}
.mt-d span{display:block;width:clamp(32px,10.5vw,58px);height:72px;overflow:hidden;border-radius:10px;background:linear-gradient(#0000 calc(50% - 1px),#B9CB9C 0 calc(50% + 1px),#0000 0),#E6EFCF;box-shadow:inset 0 0 0 2px var(--line);font-size:clamp(34px,10vw,46px);font-weight:800;line-height:72px;text-align:center;font-variant-numeric:tabular-nums}
.mt-d i{display:block;font-style:normal;white-space:pre;transform:translateY(calc(var(--v)*-72px));transition:transform .6s cubic-bezier(.3,.9,.3,1)}
.mt-d .z{color:#7F9A6B}
.mt-t b{font-size:22px}
.mt-u{text-align:center;font-weight:700;margin:6px 0 0}
.mt dl{margin:10px 0 0}.mt dl div{display:flex;justify-content:space-between;gap:14px;padding:9px 0;border-top:1px dashed #9DB581}
.mt dt{font-weight:500}.mt dd{margin:0;font-weight:800;white-space:nowrap}
@media(prefers-reduced-motion:reduce){.mt-d i{transition:none}}
"""

JS_POWER = r"""
(function(){
/*calc*/
function calc(o){
var t=(o.h||0)+(o.m||0)/60,r={sum:0,most:false,rows:[]};
function over(x,limit,first,each){return x>limit+1e-9?first+each*(Math.ceil(x-limit-1e-9)-1):0}
function add(l,a){if(a){r.sum+=a;r.rows.push([l,a])}}
if(o.k==='p'){add('رجعت بعد أكثر من 6 ساعات',over(t,6,200,50));if(!o.n)add('ما وصلك إشعار قبلها بيومين',100)}
else if(o.k==='e'||o.k==='b'){if(o.k==='b'&&t>6+1e-9){add('انطفاء المدينة فوق 6 ساعات',1000);r.most=true}add('انقطاع طارئ فوق 3 ساعات',over(t,3,50,50))}
else if(o.k==='f')add('فصل في وقت أو حالة ممنوعة',500);
else if(o.k==='r')add('رجعت بعد أكثر من ساعتين من السداد',over(t,2,100,100));
else if(o.k==='c')add('الرد تأخر عن 5 أيام عمل',over(o.d,5,100,50));
else if(o.k==='m')add('التسجيل تأخر عن 3 أيام عمل',over(o.d,3,100,20));
else add('التوصيل تأخر عن '+o.l+' يوم عمل',over(o.d,o.l,400,20));
return r}
/*end*/
__SHARED__
var f=g('cf'),H=['ساعة','ساعتين','ساعات'],T={
e:'أول 3 ساعات ما عليها تعويض، وبعدها لك 50 ريال عن كل ساعة أو جزء منها.',
p:'المخطط له حدّه 6 ساعات من وقت القطع، ولازم يوصلك إشعار قبله بيومين.',
b:'الألف ريال ممكن تنقص إذا كثر المتضررين، لأن سقف التعويض 200 مليون ريال لكل مدينة.',
f:'للبيت: رمضان، ووقت اختبارات المدارس، وبعد 12 الظهر، وبرا دوام الشركة، وقبل التاريخ المكتوب في الفاتورة. وتنمنع كمان إذا لك شكوى على الفاتورة ما انحلت.',
r:'المدة تبدأ من وقت ما يوصل الشركة إشعار السداد.',
c:'أيام العمل بس، وتبدأ من يوم العمل اللي بعد الشكوى.',m:'أيام العمل بس، وتبدأ من يوم العمل اللي بعد الطلب والمستندات كاملة.',i:'أيام العمل بس، وتبدأ من يوم العمل اللي بعد السداد.'};
function run(){var k=g('pk').value,hr='epbr'.indexOf(k)>-1,o={k:k,h:Math.min(999,Math.floor(num('ph'))),m:+g('pm').value,n:f.elements.pn.value==='1',d:Math.min(999,Math.floor(num('pd'))),l:+f.elements.pl.value},r=calc(o),s=('0000'+r.sum).slice(-5),lead=true,w,x;
show('w-t',hr);show('w-n',k==='p');show('w-d','cmi'.indexOf(k)>-1);show('w-l',k==='i');
[].forEach.call(g('md').children,function(c,i){if(s[i]!=='0'||i===4)lead=false;c.className=lead?'z':'';c.firstChild.style.setProperty('--v',s[i])});
g('mu').textContent=r.sum?(r.most?'يصل تعويضك إلى '+fmt(r.sum)+' ريال':'لك '+fmt(r.sum)+' ريال'):'ما فيه تعويض للحين';
rows(g('fr'),r.rows.map(function(z){return[z[0],fmt(z[1])+' ريال']}));g('ft').textContent=T[k];
x=many(o.h,H)+(o.m?' و'+o.m+' دقيقة':'');
w={e:'انقطعت الكهرباء عندي يوم [التاريخ] لمدة '+x+'.',p:'انقطعت الكهرباء عندي للصيانة يوم [التاريخ] لمدة '+x+(o.n?'.':'، وما وصلني إشعار قبلها بيومين.'),b:'انطفت الكهرباء عن المدينة يوم [التاريخ]، ورجعت عندي بعد '+x+'.',f:'فصلتوا الكهرباء عني يوم [التاريخ] الساعة [الوقت]، والفصل في هذا الوقت ممنوع.',r:'سددت الفاتورة يوم [التاريخ] الساعة [الوقت]، ورجعت الكهرباء بعد '+x+'.',c:'رفعت شكوى على الفاتورة برقم [رقم الشكوى] يوم [التاريخ]، وما وصلني رد لين مر '+many(o.d,['يوم عمل','يومي عمل','أيام عمل'])+'.',m:'طلبت تسجيل العداد باسمي يوم [التاريخ]، وتأخر التنفيذ لين مر '+many(o.d,['يوم عمل','يومي عمل','أيام عمل'])+'.',i:'سددت رسوم توصيل الكهرباء يوم [التاريخ]، وتأخر التوصيل لين مر '+many(o.d,['يوم عمل','يومي عمل','أيام عمل'])+'.'}[k];
g('tx').textContent='رقم حسابي [رقم الحساب]. '+w+'\nما لقيت تعويض المعايير المضمونة في فاتورتي، وحسبتها '+fmt(r.sum)+' ريال'+(r.most?' كحد أعلى':'')+'.\nأرجو مراجعة الحالة وإضافة التعويض، ورقم الشكوى عندكم.';show('mg',r.sum>0);
say(g('mu').textContent)}
f.addEventListener('submit',function(e){e.preventDefault()});f.addEventListener('input',run);run()})()
"""

POWER_CASES = [("e", "طفت فجأة"), ("p", "قطع مخطط له، للصيانة"), ("b", "طفت المدينة أو المحافظة كلها"), ("f", "فصلوها بسبب الفاتورة في وقت ممنوع"),
               ("r", "سددت وتأخر رجوعها"), ("c", "ما ردوا على شكوى الفاتورة"), ("m", "تأخر تسجيل العداد باسمي"), ("i", "تأخر توصيل الكهرباء بعد السداد")]


def power_html():
    text = ("رقم حسابي [رقم الحساب]. انقطعت الكهرباء عندي يوم [التاريخ] لمدة 6 ساعات.\nما لقيت تعويض المعايير المضمونة في فاتورتي، وحسبتها 150 ريال.\n"
            "أرجو مراجعة الحالة وإضافة التعويض، ورقم الشكوى عندكم.")
    strip = "0\n1\n2\n3\n4\n5\n6\n7\n8\n9"
    lead, cells = True, ""
    for i, c in enumerate("00150"):
        lead = lead and c == "0" and i < 4
        cells += f'<span{" class=z" if lead else ""}><i style="--v:{c}">{strip}</i></span>'
    return f'''  <form class="cf" id="cf" autocomplete="off">
    <div class="w2"><label for="pk">وش صار؟</label><select id="pk">{options(POWER_CASES)}</select></div>
    <div class="pr w2" id="w-t"><div><label for="ph">كم ساعة؟</label><input id="ph" type="text" inputmode="numeric" maxlength="3" value="6"></div>
    <div><label for="pm">ودقايق</label><select id="pm">{options([("0", "بدون"), ("15", "15 دقيقة"), ("30", "نص ساعة"), ("45", "45 دقيقة")])}</select></div></div>
    <fieldset class="w2" id="w-n" hidden><legend>وصلك إشعار قبلها بيومين؟</legend>{yes_no("pn", "نعم", "لا")}</fieldset>
    <div id="w-d" hidden><label for="pd">كم يوم عمل مر؟</label><input id="pd" type="text" inputmode="numeric" maxlength="3" value="8"></div>
    <fieldset class="w2" id="w-l" hidden><legend>وش نوع التوصيل؟</legend><label class="op"><input type="radio" name="pl" value="20" checked><span>بيت أو محل<small>المدة 20 يوم عمل</small></span></label><label class="op"><input type="radio" name="pl" value="60"><span>حمل كبير أو يحتاج شغل على الشبكة<small>المدة 60 يوم عمل</small></span></label></fieldset>
  </form>
  <div class="mt"><p class="mt-t" aria-hidden="true"><span class="mt-d" id="md">{cells}</span><b>ريال</b></p>
  <p class="mt-u" id="mu">لك 150 ريال</p>
  <dl id="fr">{dl([("انقطاع طارئ فوق 3 ساعات", "150 ريال")])}</dl></div>
  <p class="ht" id="ft">أول 3 ساعات ما عليها تعويض، وبعدها لك 50 ريال عن كل ساعة أو جزء منها.</p>
  {message("ما وصلك التعويض؟ رسالة جاهزة للشركة", text)}'''


def script(js):
    return js.replace("__SHARED__", JS_SHARED.strip()).replace("__SDR__", str(SDR)).strip()
