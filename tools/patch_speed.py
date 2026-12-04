"""Speed fix for the site. PDFs, thumbnails and quiz data load from a fast copy of the repo (Cloudflare Pages)
named in mirror.js, then GitHub Pages, then jsDelivr. The reader shows download progress, and the download
button never saves an error page as a .pdf.

Measured Dec 2026 from an Egyptian network: GitHub Pages (Fastly) ~50 KB/s, Cloudflare ~300-650 KB/s.
With mirror.js empty, the site behaves exactly as before (GitHub Pages first).

Safe to run twice. Usage: python patch_speed.py <repo folder>"""
import os, sys

root = sys.argv[1]
MARK = "/* speed-v2 */"
MIRROR_JS = ('const MIRROR=/^https:\\/\\/[^\\s"\'<>]+\\/$/.test(window.SITE_MIRROR||"")?window.SITE_MIRROR:""; '
             'const FAST=f=>MIRROR?MIRROR+f:f;')

INDEX = [
 ('<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>',
  '<script src="mirror.js"></script>\n<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>'),
 ('const CDN = "https://cdn.jsdelivr.net/gh/NURSINGDOSE/nursing-summaries@main/";',
  'const CDN = "https://cdn.jsdelivr.net/gh/NURSINGDOSE/nursing-summaries@main/";\n' + MARK + ' ' + MIRROR_JS),
 # thumbnails: fast copy -> GitHub Pages -> jsDelivr
 ('img.src=it.thumb; img.onerror=()=>{img.onerror=null; img.src=CDN+it.thumb;};',
  'img.src=FAST(it.thumb); img.onerror=()=>{ if(img.dataset.f){ img.onerror=null; img.src=CDN+it.thumb; } else { img.dataset.f="1"; img.src=it.thumb; } };'),
 # pdf.js loader with progress in the status line
 ('const openDoc=(url)=>pdfjsLib.getDocument({url,disableFontFace:true,cMapUrl:PJ+"cmaps/",cMapPacked:true,standardFontDataUrl:PJ+"standard_fonts/"});',
  'const openDoc=(url,st)=>{ const t=pdfjsLib.getDocument({url,isEvalSupported:false,disableFontFace:true,cMapUrl:PJ+"cmaps/",cMapPacked:true,standardFontDataUrl:PJ+"standard_fonts/"});\n'
  '  if(st) t.onProgress=p=>{ if(p&&p.total) st.textContent="بيفتح الملخص… "+Math.min(99,Math.round(p.loaded/p.total*100)).toLocaleString("ar-EG")+"٪"; };\n'
  '  return t; };'),
 ('$("open").href=it.file; $("dl").href=it.file;', '$("open").href=FAST(it.file); $("dl").href=FAST(it.file);'),
 # reader: try each source in order
 ('    try{ task=openDoc(it.file); pdf=await task.promise; }\n    catch(err){ if(openItem!==it) return; task=openDoc(CDN+it.file); pdf=await task.promise; }',
  '    let lastErr; for(const u of [...new Set([FAST(it.file),it.file,CDN+it.file])]){\n'
  '      try{ if(task) task.destroy(); task=openDoc(u,st); pdf=await task.promise; break; }\n'
  '      catch(err){ lastErr=err; if(openItem!==it) return; st.textContent="بيجرب مصدر تاني…"; } }\n'
  '    if(!pdf) throw lastErr;'),
 # download: each source in order, and only accept a real PDF
 ('let blob; try{ blob=await (await fetch(it.file)).blob(); }catch(x){ try{ blob=await (await fetch(CDN+it.file)).blob(); }catch(y){} }',
  'let blob; for(const u of [...new Set([FAST(it.file),it.file,CDN+it.file])]){ try{ const r=await fetch(u); if(r.ok&&/pdf/i.test(r.headers.get("content-type")||"")){ blob=await r.blob(); break; } }catch(x){} }'),
]
QUIZ = [
 ('</style></head><body>', '</style><script src="mirror.js"></script></head><body>'),
 ('for(const base of ["",CDN]){ try{ const r=await fetch(base+"quizzes/"+s+".json"+v);',
  MARK + ' ' + MIRROR_JS + '\n    for(const base of [...new Set([MIRROR,"",CDN])]){ try{ const r=await fetch(base+"quizzes/"+s+".json"+v);'),
]

def apply(path, reps):
    p = os.path.join(root, path); s = open(p, encoding="utf-8").read()
    if MARK in s: print(path, ": already patched"); return
    for old, new in reps:
        n = s.count(old)
        if n != 1: sys.exit(f"{path}: anchor found {n} times (site changed?): {old[:70]}")
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8").write(s); print(path, ": patched", len(reps), "spots")

apply("index.html", INDEX)
apply("quiz.html", QUIZ)
if not os.path.exists(os.path.join(root, "mirror.js")):
    open(os.path.join(root, "mirror.js"), "w", encoding="utf-8").write(
        "// Fast copy of this repo (Cloudflare Pages). Leave empty to use GitHub Pages only.\n"
        "// Example: window.SITE_MIRROR=\"https://nursing-summaries.pages.dev/\";  (must end with /)\n"
        "window.SITE_MIRROR=\"\";\n")
    print("mirror.js : created (empty)")
