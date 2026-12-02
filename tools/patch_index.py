"""Adds a "Dose Rush" button to every question-bank block on the site's index.html.
Safe to run twice (does nothing if the button is already there).

Usage: python patch_index.py <in index.html> <out index.html>
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
html = open(src, encoding="utf-8").read()
if "run.html?s=" in html:
    print("already patched"); open(dst, "w", encoding="utf-8").write(html); sys.exit(0)

CSS_ANCHOR = ".qbtn i{font-style:normal;font-size:1.4rem;margin-inline-start:auto}"
CSS_ADD = (CSS_ANCHOR + "\n"
           ".qbtn.run{margin-top:8px;background:linear-gradient(135deg,#0f3b34,#17705f);color:#fff;position:relative;overflow:hidden}\n"
           ".qbtn.run::after{content:\"جديد\";position:absolute;top:0;inset-inline-start:0;background:#f0c45a;color:#3d2a00;"
           "font-size:.68rem;font-weight:700;padding:1px 9px 2px;border-end-end-radius:10px}\n"
           ".qbtn.run .cap{font-size:1.5rem;flex:none}")
JS_ANCHOR = 'const i=document.createElement("i"); i.textContent="←"; a.append(t,i); box.append(a); }'
JS_ADD = (JS_ANCHOR + "\n"
          '  if(Q.quiz){ const v=(Q.quiz.match(/[?&]v=(\\d+)/)||[])[1]; const g=document.createElement("a"); g.className="qbtn run";\n'
          '    g.href="run.html?s="+encodeURIComponent(s.slug)+(v?"&v="+v:"");\n'
          '    const c=document.createElement("span"); c.className="cap"; c.textContent="🏃"; c.setAttribute("aria-hidden","true");\n'
          '    const t2=document.createElement("div"); const b2=document.createElement("b"); b2.textContent="Dose Rush: اجري وجاوب";\n'
          '    const s2=document.createElement("span"); s2.textContent="لعبة: ادخل من باب الإجابة الصح، والغلطة بتوديك لصفحتها في الملخص"; t2.append(b2,s2);\n'
          '    const i2=document.createElement("i"); i2.textContent="←"; g.append(c,t2,i2); box.append(g); }')

for anchor in (CSS_ANCHOR, JS_ANCHOR):
    if html.count(anchor) != 1:
        sys.exit(f"anchor not found exactly once: {anchor[:60]}... (the site changed; patch by hand)")
html = html.replace(CSS_ANCHOR, CSS_ADD).replace(JS_ANCHOR, JS_ADD)
open(dst, "w", encoding="utf-8").write(html)
print("patched ->", dst)
