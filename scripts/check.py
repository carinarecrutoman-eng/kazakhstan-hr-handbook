"""Validate built links, metadata, structured data, sitemap and public source hygiene."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];site=R/'_site';errors=[]
class Doc(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.h1=0;self.canonical=[];self.desc=[];self.lang=None;self.in_json=False;self.data='';self.schemas=[];self.ids=set();self.fragments=[]
 def handle_starttag(self,t,attrs):
  d=dict(attrs)
  if t=='html':self.lang=d.get('lang')
  if t=='h1':self.h1+=1
  if 'id' in d:self.ids.add(d['id'])
  if t=='meta' and d.get('name')=='description':self.desc.append(d.get('content'))
  if t=='link' and d.get('rel')=='canonical':self.canonical.append(d.get('href'))
  for k in ('href','src'):
   if k in d:self.links.append(d[k])
  if t=='script' and d.get('type')=='application/ld+json':self.in_json=True;self.data=''
 def handle_data(self,data):
  if self.in_json:self.data+=data
 def handle_endtag(self,t):
  if t=='script' and self.in_json:
   self.schemas.append(json.loads(self.data));self.in_json=False
parsed={}
for f in site.rglob('*.html'):
 d=Doc();d.feed(f.read_text());parsed[f.resolve()]=d
 if d.h1!=1 or len(d.canonical)!=1 or len(d.desc)!=1 or not d.lang or not d.schemas:errors.append(f'Metadata: {f.relative_to(site)}')
for f,d in parsed.items():
 for link in d.links:
  u=urlsplit(link)
  if u.scheme or u.netloc:continue
  if u.path.startswith('/'):errors.append(f'Root-relative URL breaks project deployment: {link}');continue
  target=(f.parent/unquote(u.path)).resolve() if u.path else f
  if not target.is_relative_to(site.resolve()) or not target.exists():errors.append(f'Broken local link: {f.name}: {link}')
  if u.fragment and target in parsed and u.fragment not in parsed[target].ids:errors.append(f'Broken fragment {link}')
canon=[d.canonical[0] for f,d in parsed.items() if f.name!='404.html']
sitemap=ET.parse(site/'sitemap.xml');urls=[e.text for e in sitemap.findall('.//{*}loc')]
if set(urls)!=set(canon) or len(canon)!=len(set(canon)):errors.append('Sitemap/canonical mismatch')
for f in R.rglob('*.md'):
 if '_site' in f.parts or '.git' in f.parts:continue
 for dest in re.findall(r'\]\(([^\s)]+)\)',f.read_text()):
  if not urlsplit(dest).scheme and not (f.parent/dest.split('#')[0]).exists():errors.append(f'Markdown link: {f.relative_to(R)} -> {dest}')
patterns=[r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',r'gh[pousr]_[A-Za-z0-9]{20,}',r'github_pat_[A-Za-z0-9_]{20,}',r'AKIA[A-Z0-9]{16}',r'/Users/[^/]+/',r'\b(?:250\s?000|280\s?000|600\s?000|140\s?₸)\b']
for f in R.rglob('*'):
 if not f.is_file() or '_site' in f.parts or '.git' in f.parts or '__pycache__' in f.parts or f.suffix=='.py':continue
 text=f.read_text()
 if any(re.search(p,text) for p in patterns):errors.append(f'Privacy/stale-content review: {f.relative_to(R)}')
for name in ('data/company.json','content/pages.json','content/sources.json'):json.loads((R/name).read_text())
if errors:raise SystemExit('\n'.join(errors))
print(f'PASS: {len(parsed)} HTML files, {len(urls)} sitemap URLs, local/Markdown links, JSON, metadata and basic hygiene.')
