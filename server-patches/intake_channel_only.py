#!/usr/bin/env python3
"""يضيف لبوت أمازون (~/amazon-bot/intake_bot.py) أمر «قروب فقط»:
ينشر المنشور في القناة الحين، وصفحة الموقع تنتظر الدورة الجاية (كل 3 ساعات مع --publish-next).
ياخذ نسخة احتياطية، يتأكد من كل نص، ويفحص الكود قبل ما يبدّل الملف."""
import os, py_compile, shutil, stat, sys, time
from pathlib import Path

P = Path(os.path.expanduser(os.environ.get("WF_AMZ", "~/amazon-bot"))) / "intake_bot.py"
src = P.read_text(encoding="utf-8")
SEND_OLD = 'r"(?:نشر\\s*(?:الحين|الآن|الان)|[اإأ]رس(?:ا)?ل\\s*(?:لل|ل|ال|في\\s*ال|على\\s*ال)?\\s*(?:قروب|جروب|قناة|قناه))\\s*(\\d*)"'
SEND_NEW = ('r"(?:نشر\\s*(?:الحين|الآن|الان)|[اإأ]رس(?:ا)?ل\\s*(?:لل|ل|ال|في\\s*ال|على\\s*ال)?\\s*(?:قروب|جروب|قناة|قناه|تلجرام|تليجرام)'
            '|(?:نشر\\s*(?:في\\s*)?(?:ال)?)?(?:قروب|جروب|قناة|قناه|تلجرام|تليجرام)(?=\\s*فقط))\\s*(فقط)?\\s*(\\d*)"')
EDITS = [
    ("    m = re.fullmatch(" + SEND_OLD + ", text)\n    if m:\n        n = int(m.group(1)) if m.group(1) else None\n",
     "    m = re.fullmatch(" + SEND_NEW + ", text)\n    if m:\n        only = bool(m.group(1))  # قروب فقط: الموقع مع الدورة الجاية\n"
     "        n = int(m.group(2)) if m.group(2) else None\n"),
    ('''        reply(f"✅ القناة: نزل «{first_line(d['text'])[:60]}». جاري نشر صفحة الموقع...")\n        reply(site_publish(d))\n        return\n''',
     '''        if only:\n'''
     '''            if d.get("link"):\n'''
     '''                st.setdefault("site_queue", []).append(d)\n'''
     '''                save_state(st)\n'''
     '''                reply(f"✅ القناة: نزل «{first_line(d['text'])[:60]}».\\n"\n'''
     '''                      f"🌐 صفحة الموقع تنزل مع الدورة الجاية الساعة {next_slot()} بتوقيت الرياض، وأرسل لك رابطها.")\n'''
     '''            else:\n'''
     '''                reply(f"✅ القناة: نزل «{first_line(d['text'])[:60]}». ما فيه رابط أمازون، فما له صفحة في الموقع.")\n'''
     '''            return\n'''
     '''        reply(f"✅ القناة: نزل «{first_line(d['text'])[:60]}». جاري نشر صفحة الموقع...")\n        reply(site_publish(d))\n        return\n'''),
    ("def publish_next():\n",
     "def site_queue_run(st):\n"
     "    \"\"\"ينشر صفحات الموقع المؤجلة (منشورات «قروب فقط»). يشيل كل وحدة قبل نشرها عشان ما تتكرر لو صار خطأ.\"\"\"\n"
     "    while st.get(\"site_queue\"):\n"
     "        d = st[\"site_queue\"].pop(0)\n"
     "        save_state(st)\n"
     "        reply(f\"🌐 صفحة «{first_line(d['text'])[:60]}» (المؤجلة):\\n\" + site_publish(d))\n"
     "\n\ndef publish_next():\n"),
    ('    st = load_state()\n    while st["queue"]:\n',
     '    st = load_state()\n    site_queue_run(st)\n    while st["queue"]:\n'),
    ('    "   • نشر الحين (أو: ارسال للقروب) ← ينزل في القناة والموقع فوراً، ويرد عليك برابط الصفحة\\n\\n"\n',
     '    "   • نشر الحين (أو: ارسال للقروب) ← ينزل في القناة والموقع فوراً، ويرد عليك برابط الصفحة\\n"\n'
     '    "   • قروب فقط ← ينزل في القناة الحين، وصفحة الموقع مع الدورة الجاية (كل 3 ساعات)\\n\\n"\n'),
]
if "def site_queue_run" in src:
    print("التعديل موجود من قبل، ما غيرت شي."); sys.exit(0)
new = src
for old, rep in EDITS:
    if new.count(old) != 1:
        sys.exit("وقفت بدون تعديل: نص متوقع موجود %d مرة:\n%s" % (new.count(old), old[:90]))
    new = new.replace(old, rep, 1)
tmp = P.with_name("intake_bot.py.new")
tmp.write_text(new, encoding="utf-8")
try:
    py_compile.compile(str(tmp), doraise=True)
except py_compile.PyCompileError as e:
    tmp.unlink(); sys.exit("وقفت بدون تعديل: خطأ في الكود الجديد: %s" % e)
bak = P.with_name("intake_bot.py.bak_" + time.strftime("%m%d_%H%M%S"))
shutil.copy2(P, bak)
os.chmod(tmp, stat.S_IMODE(P.stat().st_mode))
os.replace(tmp, P)
print("خلصت ✅ النسخة الاحتياطية:", bak.name)
print("جرّب: جهز منتج، ثم أرسل للبوت: قروب فقط")
