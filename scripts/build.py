"""Dependency-free static build. Only explicit public assets enter _site."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse, base64, html, json, re, shutil, posixpath
R=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser()
ap.add_argument('--base-url',default='http://localhost:8000')
ap.add_argument('--production',action='store_true')
a=ap.parse_args();base=a.base_url.rstrip('/')
u=urlsplit(base)
if not u.netloc or u.query or u.fragment or (a.production and (u.scheme!='https' or u.hostname in ('localhost','example.com'))):
 raise SystemExit('Provide a valid site URL; production requires the actual HTTPS Pages URL.')
site=R/'_site'
if site.exists():shutil.rmtree(site)
site.mkdir()
pages=json.loads((R/'content/pages.json').read_text())
sources=json.loads((R/'content/sources.json').read_text())
company=json.loads((R/'data/company.json').read_text())
esc=lambda s:html.escape(str(s),quote=True)
def put(path,text):
 p=site/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')
def inline(text,md=False):
 if md:
  return re.sub(r'\]\(([^:)]+)\.html\)',r'](\1.md)',text)
 result=[];start=0
 for m in re.finditer(r'\[([^\]]+)\]\(([^\s)]+)\)',text):
  label,href=m.groups()
  if urlsplit(href).scheme not in ('','https','http'):raise ValueError(href)
  result.extend([esc(text[start:m.start()]),f'<a href="{esc(href)}">{esc(label)}</a>']);start=m.end()
 result.append(esc(text[start:]));return ''.join(result)
def blocks_html(blocks):
 out=[]
 for kind,data in blocks:
  if kind in ('h2','p'):out.append(f'<{kind}>{inline(data)}</{kind}>')
  elif kind=='ul':out.append('<ul>'+''.join('<li>'+inline(v)+'</li>' for v in data)+'</ul>')
  elif kind=='table':out.append('<div class="table-scroll"><table><thead><tr>'+''.join('<th scope="col">'+inline(v)+'</th>' for v in data[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(v)+'</td>' for v in row)+'</tr>' for row in data[1:])+'</tbody></table></div>')
  else:raise ValueError(kind)
 return '\n'.join(out)
def md_text(pg):
 lines=['# '+pg['title'],'',pg['description'],'']
 for kind,data in pg['blocks']:
  if kind=='p':lines.extend([inline(data,True),''])
  elif kind=='h2':lines.extend(['## '+data,''])
  elif kind=='ul':lines.extend(['- '+inline(v,True) for v in data]+[''])
  elif kind=='table':lines.extend(['| '+' | '.join(data[0])+' |','| '+' | '.join(['---']*len(data[0]))+' |']+['| '+' | '.join(row)+' |' for row in data[1:]]+[''])
 if pg['sources']:lines+=['## Источники / Sources','']+['- ['+sources[k][0]+']('+sources[k][1]+')' for k in pg['sources']]+['']
 lines+=['Проверено / Reviewed: '+pg['reviewed']+'.','']
 return '\n'.join(lines)
def shell(path,title,description,body,lang='ru',reviewed='2026-12-15',alternate=None,extra_schema=None):
 parent=posixpath.dirname(path)
 rel=lambda target:posixpath.relpath(target,parent or '.')
 canonical=base+'/'+path
 ld={'@context':'https://schema.org','@graph':[dict(company['@graph'][0],logo={'@type':'ImageObject','url':base+'/assets/recrutoman-logo.png','width':485,'height':96}),{'@type':'WebSite','@id':base+'/#website','url':base+'/index.html','name':'Kazakhstan HR Handbook','publisher':{'@id':'https://recrutoman.kz/#organization'}},{'@type':'WebPage','@id':canonical+'#webpage','url':canonical,'name':title,'description':description,'inLanguage':lang,'isPartOf':{'@id':base+'/#website'},'dateModified':reviewed}]}
 if extra_schema:ld['@graph']+=extra_schema
 alt=''
 if alternate:
  altlang='en' if lang=='ru' else 'ru'
  alt=f'<link rel="alternate" hreflang="{altlang}" href="{base}/{alternate}.html"><link rel="alternate" hreflang="{lang}" href="{canonical}">'
 return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="google-site-verification" content="Stzlz-JGd3eCIbexlcJ25upMT_Z492mdAbT1mcehOmo"><meta name="msvalidate.01" content="FF232822ED29A2A9F671DF6439E0D7EB">
<title>{esc(title)} | Recrutoman</title><meta name="description" content="{esc(description)}">
<meta name="robots" content="{'index,follow' if a.production and path!='404.html' else 'noindex,nofollow'}"><link rel="canonical" href="{esc(canonical)}">{alt}
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{esc(canonical)}"><meta property="og:site_name" content="Kazakhstan HR Handbook"><meta property="og:image" content="{base}/assets/og-recrutoman.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Recrutoman"><meta name="twitter:card" content="summary_large_image"><link rel="icon" type="image/png" sizes="32x32" href="{rel('assets/favicon-32.png')}"><link rel="apple-touch-icon" href="{rel('assets/apple-touch-icon.png')}"><style>.brand{{display:flex;align-items:center;gap:14px;color:var(--muted)}}.brand img{{display:block;height:48px;width:auto}}.brand span{{font-weight:600;font-size:12px;letter-spacing:.12em;padding-left:14px;border-left:1px solid var(--line)}}@media(max-width:680px){{.brand img{{height:40px}}}}</style>
<link rel="stylesheet" href="{rel('assets/style.css')}"><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False).replace('<',chr(92)+'u003c')}</script></head>
<body><a class="skip" href="#main">{'Skip to content' if lang=='en' else 'К содержанию'}</a><header><a class="brand" href="{rel('index.html')}"><img src="{rel('assets/recrutoman-logo.png')}" width="243" height="48" alt="Recrutoman"><span>HR HANDBOOK</span></a><nav aria-label="{'Navigation' if lang=='en' else 'Навигация'}"><a href="{rel('ru/pricing.html')}">Условия</a><a href="{rel('ru/team.html')}">Команда</a><a href="{rel('sources.html')}">Источники</a><a href="{rel('en/index.html')}">EN</a></nav></header>
<main id="main"><div class="eyebrow">KAZAKHSTAN · EMPLOYER GUIDE</div><h1>{esc(title)}</h1><p class="lead">{esc(description)}</p><div class="reviewed">{'Public facts reviewed' if lang=='en' else 'Публичные факты проверены'}: {reviewed}</div><article>{body}</article></main>
<footer><strong>Recrutoman · Kazakhstan HR Handbook</strong><p>{'Planning guidance, not a legal opinion. Service terms are agreed by contract.' if lang=='en' else 'Методические материалы не заменяют правовую экспертизу. Условия услуг определяются договором.'}</p><a href="https://recrutoman.kz/contacts/">{'Contact Recrutoman' if lang=='en' else 'Связаться с Recrutoman'}</a> · <a href="{rel('sources.html')}">{'Sources' if lang=='en' else 'Источники'}</a></footer></body></html>'''
for pg in pages:
 body=blocks_html(pg['blocks'])
 if pg['sources']:body+='<aside><h2>'+('Sources' if pg['lang']=='en' else 'Источники')+'</h2><ul>'+''.join(f'<li><a href="{esc(sources[k][1])}">{esc(sources[k][0])}</a></li>' for k in pg['sources'])+'</ul></aside>'
 put(pg['path']+'.html',shell(pg['path']+'.html',pg['title'],pg['description'],body,pg['lang'],pg['reviewed'],pg['alternate'],company['@graph'][1:] if pg['path']=='ru/team' else None))
 dest=R/(pg['path']+'.md');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(md_text(pg),encoding='utf-8')
calc='''<p>Введите количество и собственную ставку. Результат — арифметический сценарий, а не коммерческое предложение Recrutoman. В калькулятор не заложены тарифы, налоги и дополнительные расходы.</p><form id="budget"><label for="qty">Количество единиц (сотрудников, дел или наймов)</label><input id="qty" type="number" min="1" max="1000000" step="1" value="10" required><label for="rate">Ваша ставка за единицу, ₸</label><input id="rate" type="number" min="0.01" max="1000000000" step="0.01" placeholder="Введите согласованную ставку" required><button type="submit">Рассчитать</button></form><p><output id="result" aria-live="polite">Введите ставку для расчёта.</output></p><p>Период и единицы определяются вашим сценарием: месячную ставку нельзя смешивать с разовой. Вводимые данные не отправляются на сервер. <a href="../ru/pricing.html">Публичные условия услуг</a>.</p><noscript>Без JavaScript умножьте количество на ставку вручную.</noscript><script src="../assets/calculator.js" defer></script>'''
put('calculators/index.html',shell('calculators/index.html','Калькулятор бюджета HR-задачи','Учебный расчёт по вашему количеству и ставке.',calc))
put('404.html',shell('404.html','Страница не найдена','Проверьте адрес страницы.',f'<p><a href="{esc(base)}/index.html">Открыть справочник</a></p>'))
shutil.copytree(R/'assets',site/'assets');[(site/'assets'/n).write_bytes(base64.b64decode(d)) for b in sorted((R/'brand').glob('*.json')) for n,d in json.loads(b.read_text()).items()]
shutil.copytree(R/'data',site/'data')
put('.nojekyll','')
urls=[pg['path']+'.html' for pg in pages]+['calculators/index.html']
put('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{esc(base+"/"+v)}</loc><lastmod>{next((pg["reviewed"] for pg in pages if pg["path"]+".html"==v), "2026-12-15")}</lastmod></url>' for v in urls)+'</urlset>')
# robots.txt at a project subpath is informational; host-root policy is controlled by GitHub.
put('robots.txt','User-agent: *\n'+('Allow: /\nSitemap: '+base+'/sitemap.xml\n' if a.production else 'Disallow: /\n'))
print(f'Built {len(urls)} content pages in {site}; production={a.production}')
