"""Build the portable Dost website with Python's standard library."""
from pathlib import Path
from html import escape as e
import json
import zipfile
import re
import hashlib
from urllib.parse import quote
from visuals import breakdown, timeline, flow

ROOT = Path(__file__).resolve().parent.parent
REPORTS = json.loads((ROOT / 'content/reports.json').read_text())
GENERATED_PATH = ROOT / 'content/media-generated.json'
GENERATED = json.loads(GENERATED_PATH.read_text()) if GENERATED_PATH.exists() else {}
MEDIA = GENERATED.get('items', []) + json.loads((ROOT / 'content/media.json').read_text())
for year_text, pdf in GENERATED.get('reports', {}).items():
 year = int(year_text)
 record = next((r for r in REPORTS if r['year'] == year), None)
 if record is None:
  record = {'year': year, 'type': 'records'}
  REPORTS.append(record)
 if record['type'] != 'report':
  record.update({'type': 'report', 'label': 'Annual report', 'title': f'{year} annual report',
   'description': f'Dost’s published annual report for {year}.',
   'paragraphs': ['Read the full annual report in the downloadable PDF below.'],
   'note': 'The downloadable document is provided by Dost. Financial figures have not been extracted into this summary.'})
  record.pop('metrics', None)
 record['pdf'] = pdf
REPORTS.sort(key=lambda r: r['year'], reverse=True)
ARCHIVE_RANGE = f'{min(r["year"] for r in REPORTS)}–{max(r["year"] for r in REPORTS)}'
TEAM = json.loads((ROOT / 'content/team.json').read_text())
PROGRAMS = json.loads((ROOT / 'content/programs.json').read_text())
SITE = json.loads((ROOT / 'content/site.json').read_text())
ORG = json.loads((ROOT / 'content/org.json').read_text())
EIN = ORG['ein']
IRS_SEARCH = ORG['verify'][0]['url']
# The total is added up from the reports that give a count, so it cannot drift away from them.
COUNTED = sorted((r['year'], r['counted']['n'], r['counted']['unit']) for r in REPORTS if r.get('counted'))
TOTAL = sum(n for _, n, _ in COUNTED)
PER_HOUSEHOLD = SITE['total']['perHousehold']
PEOPLE_ESTIMATE = TOTAL * PER_HOUSEHOLD // 100 * 100
assert TOTAL * PER_HOUSEHOLD % 100, 'The estimate note says "we round down"; reword it in content/site.json when the product is already a round hundred.'
NUMBER_WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
SITE_URL = 'https://dostforgood.org'
SOCIAL_IMAGE = 'assets/social-card.jpg'
PEOPLE = {person['id']: person for person in TEAM}
DONATE = 'donate.html'
GIVEBUTTER = 'https://givebutter.com/dostforgood'
GIVEBUTTER_SCRIPT = 'https://widgets.givebutter.com/latest.umd.cjs?acct=IE3iwDtDjUxngJQc&p=other'
CONTACT_EMAIL = 'support@dostforgood.org'
STYLE_VERSION = hashlib.sha256((ROOT / 'assets/site.css').read_bytes()).hexdigest()[:12]
SCRIPT_VERSION = hashlib.sha256((ROOT / 'assets/site.js').read_bytes()).hexdigest()[:12]
ARROW = '<span class="arrow" aria-hidden="true">↗</span>'
ICONS = {
 'heart':'<path d="M20.5 4.6a5.4 5.4 0 0 0-7.6 0L12 5.5l-.9-.9a5.4 5.4 0 0 0-7.6 7.6L12 21l8.5-8.8a5.4 5.4 0 0 0 0-7.6Z"/>',
 'book':'<path d="M3 4h6c2 0 3 1 3 2v15c0-2-2-3-4-3H3V4Zm18 0h-6c-2 0-3 1-3 2v15c0-2 2-3 4-3h5V4Z"/>',
 'check':'<path d="M12 2 3 6v6c0 5 9 10 9 10s9-5 9-10V6l-9-4Z"/><path d="m8 12 3 3 5-6"/>'
}
def icon(name):
 return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+ICONS[name]+'</svg>'
def brand(p=''):
 return f'<a class="brand" href="{p}index.html" aria-label="Dost home"><span class="wordmark">dost</span></a>'
NAV = [('work','work.html','Our work'),('impact','impact.html','Impact'),('accountability','accountability.html','Accountability'),('about','about.html','About'),('contact','contact.html','Contact')]
def header(p='',current=''):
 links=''.join(f'<a href="{p}{href}"'+(' aria-current="page"' if key==current else '')+f'>{label}</a>' for key,href,label in NAV)
 return f'''<a class="skip" href="#main">Skip to content</a>
 <div class="topbar" role="region" aria-label="Organization status"><div class="container"><span>Supporting families in Afghanistan since 2018</span><a href="{p}accountability.html">501(c)(3) public charity · EIN {EIN} <span aria-hidden="true">→</span></a></div></div>
 <header class="header"><div class="container header-inner">{brand(p)}
 <nav class="nav" id="navigation" aria-label="Main navigation">{links}</nav>
 <a class="button small" href="{p}{DONATE}">Donate {ARROW}</a><button class="menu-toggle" aria-controls="navigation" aria-expanded="false" aria-label="Toggle navigation">Menu</button></div></header>'''
def footer(p=''):
 return f'''<footer class="footer"><div class="container"><h2 class="sr-only">Site links</h2><div class="footer-main"><div class="footer-brand">{brand(p)}<p>Food, medical care and education for families in Afghanistan. A penny in, a penny out.</p></div><div><h3>Dost</h3><div class="footer-links"><a href="{p}work.html">Our work</a><a href="{p}impact.html">Impact</a><a href="{p}reports/index.html">Distribution reports</a><a href="{p}about.html">About</a></div></div><div><h3>Accountability</h3><div class="footer-links"><a href="{p}accountability.html">Legal status &amp; documents</a><a href="{p}accountability.html#money">Where the money goes</a><a href="{p}privacy.html">Privacy &amp; protection</a></div></div><div><h3>Give</h3><div class="footer-links"><a href="{p}{DONATE}">Donate</a><a href="{p}{DONATE}#more-ways">Employer matching</a><a href="{p}contact.html">Contact</a><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></div></div></div><div class="footer-legal"><p><strong>Dost</strong> is a 501(c)(3) public charity, EIN {EIN}. Gifts are tax-deductible in the United States to the extent allowed by law.</p><p>{e(ORG["city"])} · <a href="{IRS_SEARCH}">Verify on IRS.gov <span aria-hidden="true">↗</span></a></p></div><div class="footer-bottom"><span>© 2026 Dost</span><span>Photographs © Dost</span></div></div></footer>'''
def cta(p=''):
 return f'''<section class="cta"><div class="container cta-inner"><div><p class="eyebrow">Give to Dost</p><h2>Help a family in Afghanistan this year.</h2><p>A penny in, a penny out.<br>Our goal is that 100% of what you give goes to families.</p></div><div class="cta-actions"><a class="button light" href="{p}{DONATE}">Donate {ARROW}</a><a href="{p}accountability.html#money">How we account for it <span aria-hidden="true">→</span></a></div></div></section>'''
PAGES=[]
ORGANIZATION=json.dumps({'@context':'https://schema.org','@type':'NGO','name':'Dost','legalName':ORG['legalName'],'url':SITE_URL+'/','email':CONTACT_EMAIL,'taxID':EIN,'nonprofitStatus':'https://schema.org/Nonprofit501c3','description':'A U.S. 501(c)(3) public charity delivering food, medical care and education support to families in Afghanistan.','areaServed':'Afghanistan','address':{'@type':'PostalAddress','addressLocality':'San Francisco','addressRegion':'CA','addressCountry':'US'},'founder':{'@type':'Person','name':'Sara Daqiq'}},ensure_ascii=False)
def page(title,body,p='',description='Dost is a U.S. 501(c)(3) public charity delivering food, medical care and education support to families in Afghanistan, with public reports on what was delivered.',extra_head='',path='',current='',index=True):
 # The host serves pages without the .html ending, so canonical addresses match what visitors see.
 clean=path[:-5] if path.endswith('.html') else path
 clean=clean[:-5] if clean.endswith('index') else clean
 url=f'{SITE_URL}/{clean}'
 if index:PAGES.append(url)
 social=f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="Dost"><meta property="og:image" content="{SITE_URL}/{SOCIAL_IMAGE}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">' if index else '<meta name="robots" content="noindex">'
 data=f'<script type="application/ld+json">{ORGANIZATION}</script>' if path=='index.html' else ''
 shell=re.sub(r'>([^<]+)',lambda m:'>'+m.group(1).replace(EIN,f'<span class="nowrap">{EIN}</span>'),header(p,current)+body+footer(p))
 return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | Dost</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#203f34"><meta property="og:title" content="{e(title)} | Dost"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="website">{social}<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{p}assets/site.css?v={STYLE_VERSION}"><script src="{p}assets/site.js?v={SCRIPT_VERSION}" defer></script>{data}{extra_head}</head><body>{shell}</body></html>'''
def metrics(r):
 return ''.join(f'<div class="stat"><strong>{e(value)}</strong><span>{e(label)}</span></div>' for value,label in r.get('metrics',[]))
def record_sections(record):
 sections=[]
 for section in record.get('sections',[]):
  content=f'<section class="record-section"><h2>{e(section["heading"])}</h2>'
  content+=''.join(f'<p>{e(paragraph)}</p>' for paragraph in section.get('paragraphs',[]))
  if section.get('items'):
   content+='<ul class="record-list">'+''.join(f'<li>{e(item)}</li>' for item in section['items'])+'</ul>'
  if section.get('table'):
   table=section['table']
   content+='<div class="record-table-wrap"><table class="record-table'+(' has-total' if table.get('total') else '')+'"><caption class="sr-only">'+e(section['heading'])+'</caption><thead><tr>'+''.join(f'<th scope="col">{e(label)}</th>' for label in table['headers'])+'</tr></thead><tbody>'
   for row in table['rows']:
    content+='<tr>'
    for i,cell in enumerate(row):
     content+=f'<th scope="row">{e(cell)}</th>' if i==0 else f'<td>{e(cell)}</td>'
    content+='</tr>'
   content+='</tbody></table></div>'
  sections.append(content+'</section>')
 return ''.join(sections)
def record_sources(record):
 sources=list(record.get('sources',[]))
 if record.get('source'):
  sources.insert(0,{'url':record['source'],'label':record.get('sourceLabel','Read the original report'),'note':('Published '+record.get('sourcePublished',record.get('published',''))) if record.get('sourcePublished') or record.get('published') else ''})
 if not sources:return ''
 return '<section class="record-sources"><h2>Sources &amp; original records</h2>'+''.join(f'<div><a class="text-link" href="{e(source["url"])}">{e(source["label"])} {ARROW}</a>'+ (f'<p>{e(source["note"])}</p>' if source.get('note') else '')+'</div>' for source in sources)+'</section>'
def record_evidence(record,prefix=''):
 evidence=[]
 for item in record.get('evidence',[]):
  src=prefix+item['src']
  evidence.append(f'<section class="record-evidence"><h2>{e(item["title"])}</h2><figure><a href="{e(src)}" target="_blank" rel="noopener noreferrer" aria-label="Open the full-size image in a new tab"><img src="{e(src)}" width="{item["width"]}" height="{item["height"]}" alt="{e(item["alt"])}" loading="lazy"></a><figcaption>{e(item["caption"])}</figcaption></figure></section>')
 return ''.join(evidence)
def facts_list(rows,label):
 return f'<dl class="facts" aria-label="{e(label)}">'+''.join(f'<div><dt>{e(term)}</dt><dd>{e(detail)}</dd></div>' for term,detail in rows)+'</dl>'
def profile_content(person,prefix='',heading='h2'):
 name, role, ident = e(person['name']), e(person['role']), person['id']
 paragraphs=''.join(f'<p>{e(paragraph)}</p>' for paragraph in person['paragraphs'])
 if person.get('quote'):
  paragraphs=f'<blockquote class="profile-quote"><p>“{e(person["quote"]["text"])}”</p><footer>{e(person["quote"]["context"])}</footer></blockquote>'+paragraphs
 if person.get('facts'):
  paragraphs+=facts_list(person['facts'],f'{person["name"]} at a glance')
 duties=''
 if person.get('responsibilities'):
  duties='<h3'+(' aria-level="2"' if heading=='h1' else '')+'>Responsibilities</h3><dl class="profile-duties">'+''.join(f'<div><dt>{e(label)}</dt><dd>{e(detail)}</dd></div>' for label,detail in person['responsibilities'])+'</dl>'
 if person.get('fieldReports'):
  duties+='<p class="profile-reports">Field reports from his distributions: '+' · '.join(f'<a href="{prefix}reports/{year}.html">{year}</a>' for year in person['fieldReports'])+'</p>'
 linkedin=f'<a class="text-link" href="{e(person["linkedin"])}" target="_blank" rel="noopener noreferrer">View LinkedIn profile <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>' if person.get('linkedin') else ''
 return f'<div class="profile-header"><img src="{prefix}{e(person["image"])}" width="{person["width"]}" height="{person["height"]}" alt="{name}"><div><p class="eyebrow">The Dost team</p><{heading} id="{ident}-name">{name}</{heading}><p class="profile-role">{role}</p></div></div><div class="profile-body">{paragraphs}{duties}'+(f'<div class="profile-links">{linkedin}</div>' if linkedin else '')+'</div>'
def team_cards(p=''):
 cards=[]
 for person in TEAM:
  anchor=f' id="{person["anchor"]}"' if person.get('anchor') else ''
  cards.append(f'<a class="team-person"{anchor} href="{p}team/{person["id"]}.html" data-profile="{person["id"]}" aria-label="Read {e(person["name"])}’s profile"><img src="{p}{e(person["image"])}" width="{person["width"]}" height="{person["height"]}" loading="lazy" alt=""><div class="team-card-copy"><h3>{e(person["name"])}</h3><p class="team-role">{e(person["role"])}</p><p class="team-summary">{e(person["summary"])}</p><span class="team-read">Read profile <span aria-hidden="true">→</span></span></div></a>')
 return '<div class="team-grid team-cards">'+''.join(cards)+'</div>'
def team_profiles():
 templates=''.join(f'<template id="profile-{person["id"]}">{profile_content(person)}</template>' for person in TEAM)
 return templates+'<dialog class="profile-dialog" data-profile-dialog><button class="profile-close" type="button" data-profile-close autofocus aria-label="Close profile">Close <span aria-hidden="true">×</span></button><div data-profile-content></div></dialog>'
def row(r,p=''):
 tag_class='tag subtle' if r['type']=='records' else 'tag'
 return f'''<a class="report-row" data-report-type="{r['type']}" href="{p}{r['year']}.html"><span class="year">{r['year']}</span><div><h3>{e(r['title'])}</h3><p>{e(r['description'])}</p></div><span class="{tag_class}">{e(r['label'])}</span><span class="arrow" aria-hidden="true">→</span></a>'''
def gallery():
 slides, thumbs, fallback = [], [], []
 total=len(MEDIA)
 for i, item in enumerate(MEDIA):
  count, title = f'{i+1} of {total}', e(item['title'])
  year = str(item['year']) if item.get('year') else ''
  poster = e(item.get('thumbnail',item.get('poster',item['src'])))
  if item['type'] == 'video':
   visual = f'<video controls playsinline preload="none" poster="{e(item["poster"])}" width="{item["width"]}" height="{item["height"]}" aria-label="{title}" aria-describedby="gallery-caption"><source src="{e(item["src"])}" type="video/mp4">Your browser does not support this video. <a href="{e(item["src"])}">Open the video.</a></video>'
  else:
   responsive=f' srcset="{e(item["thumbnail"])} {item.get("thumbnailWidth",480)}w, {e(item["src"])} {item["width"]}w" sizes="(max-width:760px) 88vw, 900px"' if item.get('thumbnail') and item['width']>item.get('thumbnailWidth',480) else ''
   visual = f'<img src="{e(item["src"])}"{responsive} width="{item["width"]}" height="{item["height"]}" alt="{e(item["alt"])}" loading="lazy" draggable="false">'
  slides.append(f'<figure class="gallery-slide" id="media-slide-{i}" data-gallery-slide data-year-key="{item.get("year") or "undated"}" data-title="{title}" data-caption="{e(item["caption"])}" data-year="{e(year)}" data-poster="{poster}" style="--media-ratio:{item["width"]/item["height"]:.4f}" role="group" aria-roledescription="slide" aria-label="{count}: {title}"'+(' hidden' if i else '')+f'><div class="gallery-mat">{visual}</div></figure>')
  thumbs.append(f'<button class="gallery-thumb" type="button" data-gallery-select="{i}" aria-controls="media-slide-{i}" aria-pressed="{str(i==0).lower()}" aria-label="Show {item["type"]} {count}: {title}"><span class="thumb-image"><img src="{poster}" alt="" width="120" height="76" loading="lazy">'+('<span class="video-badge" aria-hidden="true">▶</span>' if item['type']=='video' else '')+f'</span><span>{e(item["short"])}</span></button>')
  fallback.append(f'<li><a href="{e(item["src"])}">{title}</a></li>')
 first=MEDIA[0]
 years=sorted({item['year'] for item in MEDIA if item.get('year')},reverse=True)
 year_filter=('<div class="gallery-year-filter" data-gallery-controls hidden><label for="gallery-year-select">Browse by year</label><select id="gallery-year-select" data-gallery-year-filter><option value="all">All years</option>'+''.join(f'<option value="{year}">{year}</option>' for year in years)+('<option value="undated">Other photographs</option>' if any(not item.get('year') for item in MEDIA) else '')+'</select></div>') if years else ''
 def peek(item,direction):
  return f'<button class="gallery-peek peek-{direction}" type="button" data-gallery-{direction} data-gallery-peek aria-label="View {direction}: {e(item["title"])}" hidden><img src="{e(item.get("poster",item["src"]))}" alt="" width="{item["width"]}" height="{item["height"]}" draggable="false"><span class="peek-label" aria-hidden="true">{e(item["short"])}</span></button>'
 html=f'''<div class="media-gallery" data-gallery role="region" aria-roledescription="carousel" aria-label="Photographs and video from Dost food distributions">{year_filter}<div class="gallery-slides">{peek(MEDIA[-1],'prev')}{''.join(slides)}{peek(MEDIA[1],'next')}<div class="gallery-arrows" data-gallery-controls hidden><button type="button" data-gallery-prev aria-label="Previous photograph or video">←</button><button type="button" data-gallery-next aria-label="Next photograph or video">→</button></div></div><div class="gallery-caption-row"><div class="gallery-caption" id="gallery-caption"><p class="gallery-year" data-gallery-year>{e(str(first['year']) if first.get('year') else '')}</p><h3 data-gallery-title>{e(first['title'])}</h3><p data-gallery-caption>{e(first['caption'])}</p></div><div class="gallery-controls" data-gallery-controls hidden><p class="gallery-status" role="status" aria-live="polite" aria-atomic="true"><span data-gallery-counter>01 / {total:02}</span><span class="sr-only" data-gallery-announcement>{e(first['title'])}</span></p></div></div><div class="gallery-thumbnails" data-gallery-controls role="group" aria-label="Choose a photograph or video" hidden>{''.join(thumbs)}</div><noscript><p>Explore the original photographs and video:</p><ul>{''.join(fallback)}</ul></noscript></div>'''
 # Labels mention video only when the gallery holds one.
 return html if any(item['type']=='video' for item in MEDIA) else html.replace('Photographs and video','Photographs').replace('photograph or video','photograph')
def portrait_figure(person,p=''):
 return f'<figure class="founder-portrait"><img src="{p}{e(person["image"])}" width="{person["width"]}" height="{person["height"]}" loading="lazy" alt="{e(person["name"])}"><figcaption><strong>{e(person["name"])}</strong><span>{e(person["role"])}</span></figcaption></figure>'
def total_words(p=''):
 years=[f'<span class="nowrap"><a href="{p}reports/{year}.html">{year}</a> ({n}{"" if unit=="families" else " "+unit})</span>' for year,n,unit in COUNTED]
 return {'{total}':f'{TOTAL:,}','{people}':f'{PEOPLE_ESTIMATE:,}','{product}':f'{TOTAL*PER_HOUSEHOLD:,}','{sum}':' + '.join(str(n) for _,n,_ in COUNTED),
  '{n}':NUMBER_WORDS[len(COUNTED)],'{per}':NUMBER_WORDS[PER_HOUSEHOLD],'{Per}':NUMBER_WORDS[PER_HOUSEHOLD].capitalize(),
  '{years}':', '.join(years[:-1])+' and '+years[-1],'{y2020}':f'<a href="{p}reports/2020.html">2020</a>'}
def total_text(value,p=''):
 value=e(value)
 for key,word in total_words(p).items():value=value.replace(key,word)
 return value
def total_tiles(here=False):
 t=SITE['total'];target=('' if here else 'impact.html')+'#count'
 return [dict(t['counted'],value=f'{TOTAL:,}',href=target),dict(t['estimate'],value=f'≈ {PEOPLE_ESTIMATE:,}',say=f'About {PEOPLE_ESTIMATE:,}',href=target,estimate=True)]
def numbers(p='',items=None,pair=False,here=False):
 def tile(item):
  href=item['href'] if item['href'].startswith('#') else p+item['href']
  value=f'<span aria-hidden="true">{e(item["value"])}</span><span class="sr-only">{e(item["say"])}</span>' if item.get('say') else e(item['value'])
  soft=' is-estimate' if item.get('estimate') else ''
  tag=f'<dd class="numbers-tag{soft}">{e(item["tag"])}</dd>' if item.get('tag') else ''
  return f'<div><dt>{total_text(item["label"],p)}</dt>{tag}<dd class="numbers-value{soft}">{value}</dd><dd class="numbers-detail">{total_text(item["detail"],p)} <a href="{e(href)}">{e(item["link"])}</a></dd></div>'
 return f'<dl class="numbers{" is-pair" if pair else ""}">'+''.join(tile(item) for item in (items or total_tiles(here)+SITE['numbers']))+'</dl>'
def count_method(p=''):
 m=SITE['total']['method']
 source=f' <span class="count-source">Source: <a href="{e(m["source"]["url"])}">{e(m["source"]["label"])}</a></span>'
 rows=[('Counted',total_text(m['counted'],p)),('Estimated',total_text(m['estimated'],p)+source),('Left out',total_text(m['leftOut'],p)),('Repeat families',total_text(m['repeat'],p))]
 return f'<section class="count-method" id="count" aria-labelledby="count-title"><h2 id="count-title">{e(m["title"])}</h2><dl>'+''.join(f'<div><dt>{e(k)}</dt><dd>{v}</dd></div>' for k,v in rows)+'</dl></section>'
def trust_bar(p=''):
 cells=[]
 for item in SITE['trust']:
  value=e(item["v"]).replace('EIN '+EIN,f'<span class="nowrap">EIN {EIN}</span>')
  inner=f'<span class="trust-k">{e(item["k"])}</span><span class="trust-v">{value}'+(' <span aria-hidden="true">→</span>' if item.get('href') else '')+'</span>'
  cells.append(f'<a class="trust-cell" href="{p}{item["href"]}">{inner}</a>' if item.get('href') else f'<div class="trust-cell">{inner}</div>')
 return '<section class="trust-bar" aria-label="About this organization"><div class="container trust-grid">'+''.join(cells)+'</div></section>'
def need_grid():
 return '<div class="need-grid">'+''.join(f'<article><p class="need-value">{e(item["value"])}</p><p class="need-text">{e(item["text"])}</p><p class="need-source"><a href="{e(item["url"])}">{e(item["source"])}</a><span>{e(item["date"])}</span></p></article>' for item in SITE['need'])+'</div>'
def action_link(action,p='',button=False):
 style='button' if button else 'text-link'
 if action.get('mailto'):
  message=action['mailto']
  href=f'mailto:{message.get("to",CONTACT_EMAIL)}?subject={quote(message["subject"])}&body={quote(message["body"])}'
 else:
  href=action['href'] if action['href'].startswith('http') else p+action['href']
 return f'<a class="{style}" href="{e(href)}">{e(action["label"])} <span aria-hidden="true">{"↗" if href.startswith("http") else "→"}</span></a>'
def proof(p='',years=None):
 items=[item for item in SITE['delivered'] if years is None or item['year'] in years]
 if years:items.sort(key=lambda item:years.index(item['year']))
 return '<div class="proof-grid">'+''.join(f'<a class="proof" href="{p}reports/{item["year"]}.html"><span class="proof-meta">{e(item["meta"])}</span><strong class="proof-figure{"" if any(ch.isdigit() for ch in item["value"]) else " is-text"}">{e(item["value"])}</strong><span class="proof-label">{e(item["label"])}</span><span class="proof-text">{e(item["text"])}</span><span class="proof-source">Read the {item["year"]} report <span aria-hidden="true">→</span></span></a>' for item in items)+'</div>'
FIELD=[('truck','Sacks of flour and rice are unloaded from a truck and set out in rows in the mountains.','Unloading flour and rice for a distribution'),
 ('hillside','A long line of people along a village path, each beside a food package.','Families collect food packages along a village path'),
 ('rows','Rows of white food sacks on a slope below mud-brick village houses.','Food packages set out below village houses')]
def field_strip(p=''):
 return '<div class="field-strip">'+''.join(f'<figure><img src="{p}assets/field/{name}.jpg" width="900" height="600" loading="lazy" alt="{e(alt)}"><figcaption>{e(caption)}</figcaption></figure>' for name,alt,caption in FIELD)+'</div><p class="field-credit">Photographs from Dost food distributions in Afghanistan.</p>'
def field_reports(p=''):
 figures=[]
 for r in REPORTS:
  for item in r.get('evidence',[]):
   figures.append(f'<figure class="field-report"><a class="field-report-frame" href="{p}reports/{r["year"]}.html" aria-label="Open the {r["year"]} report, which shows this post in full"><img src="{p}{e(item["src"])}" width="{item["width"]}" height="{item["height"]}" loading="lazy" alt="{e(item["alt"])}"></a><figcaption><strong>{r["year"]} · {e(r["title"])}</strong><span>{e(item["caption"])}</span><a class="text-link" href="{p}reports/{r["year"]}.html">Read the {r["year"]} report <span aria-hidden="true">→</span></a></figcaption></figure>')
 return '<div class="field-reports">'+''.join(figures)+'</div>'
def model_block(p='',link=True):
 m=ORG['model']
 rows=''.join(f'<div><dt>{e(row["k"])}</dt><dd>{e(row["v"])}</dd></div>' for row in m['rows'])
 more=f'<a class="text-link" href="{p}accountability.html#money">How we account for it <span aria-hidden="true">→</span></a>' if link else ''
 return f'<div class="split-feature model"><div><p class="eyebrow">{e(m["eyebrow"])}</p><p class="split-stat">{e(m["figure"])}</p><p class="split-lead">{e(m["lead"])}</p><p class="model-text">{e(m["text"])}</p></div><div class="split-card"><dl class="model-rows">{rows}</dl>{more}</div></div>'
def verify(p='',here=False):
 rows=''.join(f'<li><a href="{e(item["url"])}"><span class="verify-name">{e(item["name"])}</span><span class="verify-what">{e(item["what"])}</span><span class="verify-go" aria-hidden="true">↗</span></a></li>' for item in ORG['verify'])
 if not here:rows+=f'<li><a href="{p}reports/index.html"><span class="verify-name">Distribution reports</span><span class="verify-what">Six reports since 2018, each with its figures and its sources.</span><span class="verify-go" aria-hidden="true">→</span></a></li>'
 if not here:rows+=f'<li><a href="{p}accountability.html"><span class="verify-name">Legal status, standards and documents</span><span class="verify-what">Who Dost is in law, where the money goes and what we hold ourselves to.</span><span class="verify-go" aria-hidden="true">→</span></a></li>'
 return f'<ul class="verify-list">{rows}</ul>'
def legal_card():
 rows=''
 for term,detail in ORG['identity']:
  value=f'<a href="mailto:{e(detail)}">{e(detail)}</a>' if term=='Contact' else e(detail)
  rows+=f'<div><dt>{e(term)}</dt><dd>{value}</dd></div>'
 return f'<dl class="legal-card">{rows}</dl>'
def standards():
 return '<dl class="standards">'+''.join(f'<div><dt>{e(item["title"])}</dt><dd>{e(item["text"])}</dd></div>' for item in ORG['standards'])+'</dl>'
def after_giving():
 return '<ol class="after-giving">'+''.join(f'<li><span class="after-number" aria-hidden="true">{i:02}</span><h3>{e(item["title"])}</h3><p>{e(item["text"])}</p></li>' for i,item in enumerate(ORG['afterGiving'],1))+'</ol>'
def other_ways(p=''):
 return '<div class="ways-pair">'+''.join(f'<article><h3>{e(item["title"])}</h3><p>{e(item["text"])}</p>{action_link(item["action"],p)}</article>' for item in SITE['otherWays'])+'</div>'
def people_lines(p=''):
 return '<ul class="doc-list">'+''.join(f'<li><a href="{p}team/{person["id"]}.html"><span class="doc-name">{e(person["name"])} · {e(person["role"])}</span><span class="doc-what">{e(person["summary"])}</span><span class="doc-go" aria-hidden="true">→</span></a></li>' for person in TEAM)+'</ul>'
def paged():
 return [r for r in REPORTS if r.get('page',True)]
def report_links(p=''):
 return ', '.join(f'<a href="{p}reports/{r["year"]}.html">{r["year"]}</a>' for r in reversed(paged()))
def other_years():
 return '<dl class="other-years">'+''.join(f'<div><dt>{r["year"]}</dt><dd>{e(r["brief"])}</dd></div>' for r in REPORTS if not r.get('page',True))+'</dl>'
def documents(p=''):
 rows=[(ORG['verify'][1]['url'],'IRS determination letter','PDF on IRS.gov · February 2, 2024',True),
  (IRS_SEARCH,'IRS Tax Exempt Organization Search',f'Dost’s current status · search EIN {EIN}',True),
  (p+'reports/index.html','Distribution reports','Six reports, 2018 to 2025',False),
  (p+'privacy.html','Privacy and protection','How we protect families and your information',False)]
 return '<ul class="doc-list">'+''.join(f'<li><a href="{e(href)}"'+(' download' if href.endswith('.zip') else '')+f'><span class="doc-name">{e(name)}</span><span class="doc-what">{e(what)}</span><span class="doc-go" aria-hidden="true">{"↗" if external else "↓" if href.endswith(".zip") else "→"}</span></a></li>' for href,name,what,external in rows)+'</ul>'
def faq(p='',only=None,opened=False):
 items=[item for i,item in enumerate(SITE['faq']) if only is None or i in only]
 return '<div class="questions">'+''.join(f'<details{" open" if opened else ""}><summary>{e(item["q"])}</summary><p>{item["a"].replace("{DONATE}",p+DONATE).replace("{P}",p)}</p></details>' for item in items)+'</div>'
def area_links(p=''):
 return ''.join(f'<article><span class="focus-index" aria-hidden="true">{i:02}</span><h3>{e(program["title"])}</h3><p>{e(program["description"])}</p><p class="focus-proof">{e(program["proof"])}</p><a href="{p}programs/{program["id"]}.html">Explore {e(program["title"].lower())} <span aria-hidden="true">→</span></a></article>' for i,program in enumerate((x for x in PROGRAMS if x["eyebrow"].startswith("Area")),1))
def fill(template,p=''):
 text=(ROOT/template).read_text()
 for token, value in {
  '{{DONATE}}':p+DONATE,
  '{{GALLERY}}':gallery,
  '{{TEAM_CARDS}}':lambda:team_cards(p),
  '{{TEAM_PROFILES}}':team_profiles,
  '{{CTA}}':lambda:cta(p),
  '{{TRUST_BAR}}':lambda:trust_bar(p),
  '{{NUMBERS}}':lambda:numbers(p,here=True),
  '{{TOTAL}}':lambda:numbers(p,total_tiles(),pair=True),
  '{{COUNT_METHOD}}':lambda:count_method(p),
  '{{PROOF_FEATURED}}':lambda:proof(p,SITE['featured']),
  '{{PROOF}}':lambda:proof(p),
  '{{FIELD_STRIP}}':lambda:field_strip(p),
  '{{FIELD_REPORTS}}':lambda:field_reports(p),
  '{{MODEL}}':lambda:model_block(p),
  '{{MODEL_HERE}}':lambda:model_block(p,link=False),
  '{{VERIFY}}':lambda:verify(p),
  '{{VERIFY_HERE}}':lambda:verify(p,here=True),
  '{{LEGAL_CARD}}':legal_card,
  '{{STANDARDS}}':standards,
  '{{AFTER_GIVING}}':after_giving,
  '{{OTHER_WAYS}}':lambda:other_ways(p),
  '{{REPORT_LINKS}}':lambda:report_links(p),
  '{{DOCUMENTS}}':lambda:documents(p),
  '{{NEED}}':need_grid,
  '{{FAQ}}':lambda:faq(p),
  '{{PEOPLE_LINES}}':lambda:people_lines(p),
  '{{FAQ_GIVING}}':lambda:faq(p,only=(1,2,3,5,6)),
  '{{AREAS}}':lambda:area_links(p),
  '{{TIMELINE}}':lambda:timeline(SITE['timeline']),
  '{{FLOW}}':lambda:flow(SITE['flow']),
  '{{CONTACT_EMAIL}}':CONTACT_EMAIL,
  '{{GIVEBUTTER}}':GIVEBUTTER,
  '{{EIN}}':EIN,
  '{{FOUNDER_QUOTE}}':e(SITE['founder']['quote']),
  '{{FOUNDER_CONTEXT}}':e(SITE['founder']['context']),
  '{{PORTRAIT_SARA}}':lambda:portrait_figure(PEOPLE['sara-daqiq'],p),
 }.items():
  if token in text:text=text.replace(token,value() if callable(value) else value)
 assert '{{' not in text, f'Unfilled token in {template}'
 return text
# Pages retired in the December 2026 trust review are removed from the built site.
for stale in ['get-involved.html','reports/2023.html','reports/2024.html','reports/2026.html','programs/afghan-girls-build.html']:
 (ROOT/stale).unlink(missing_ok=True)
home=fill('content/home.html')
(ROOT/'index.html').write_text(page('Food, medical care and education for families in Afghanistan',home,path='index.html'))
for name,title,description,current in [
 ('work','Our work','Food packages, medical support and education for families in Afghanistan, organized on the ground by Dost’s Country Coordinator.','work'),
 ('impact','What your support has delivered','Food packages, cash, medical care and school costs for families in Afghanistan: six Dost distributions since 2018, each linked to its report.','impact'),
 ('accountability','Accountability','Dost is a 501(c)(3) public charity, EIN 92-3493451. Its legal status, where the money goes, how support reaches families, and the documents behind it.','accountability'),
 ('about','About Dost','Dost began in 2018 as an Eid appeal for four families and became a 501(c)(3) public charity in 2023. Its story, its years and the people responsible.','about')]:
 (ROOT/f'{name}.html').write_text(page(title,fill(f'content/{name}.html'),description=description,path=f'{name}.html',current=current))
(ROOT/'team').mkdir(exist_ok=True)
for person in TEAM:
 body=f'<main id="main"><article class="container profile-page"><div class="breadcrumbs"><a href="../index.html">Home</a> / <a href="../about.html#team">About</a> / {e(person["name"])}</div>{profile_content(person,"../","h1")}<div class="profile-page-back"><a class="text-link" href="../about.html#team">← The people behind Dost</a></div></article></main>'
 (ROOT/f'team/{person["id"]}.html').write_text(page(person['name'],body,'../',person['paragraphs'][0],path=f'team/{person["id"]}.html',current='about'))
(ROOT/'programs').mkdir(exist_ok=True)
AREAS=[program for program in PROGRAMS if program.get('page',True)]
for program in AREAS:
 paragraphs=''.join(f'<p>{e(paragraph)}</p>' for paragraph in program['paragraphs'])
 image=program.get('image')
 figure=f'<figure class="article-photo"><img src="../{e(image["src"])}" width="{image["width"]}" height="{image["height"]}" alt="{e(image["alt"])}"><figcaption>{e(image["caption"])}</figcaption></figure>' if image else ''
 stats=f'<div class="article-stats">{metrics(program)}</div>' if program.get('metrics') else ''
 note=f'<p class="article-note">{e(program["note"])}</p>' if program.get('note') else ''
 others=''.join(f'<a href="{other["id"]}.html"><span>{e(other["eyebrow"].split(" · ")[0])}</span>{e(other["title"])} <span aria-hidden="true">→</span></a>' for other in AREAS if other is not program)
 body=f'<main id="main"><article class="container article"><section class="page-intro"><div class="breadcrumbs"><a href="../index.html">Home</a> / <a href="../work.html">Our work</a> / {e(program["title"])}</div><p class="eyebrow">{e(program["eyebrow"])}</p><h1>{e(program["title"])}</h1><p>{e(program["description"])}</p></section>{figure}{stats}<div class="article-body"><h2>{e(program["bodyHeading"])}</h2>{paragraphs}{record_sections(program)}{note}</div>{record_sources(program)}<nav class="area-nav" aria-label="More of our work">{others}</nav><div class="actions"><a class="text-link" href="../work.html">← Our work</a></div></article>{cta("../")}</main>'
 (ROOT/f'programs/{program["id"]}.html').write_text(page(program['title'],body,'../',program['description'],path=f'programs/{program["id"]}.html',current='work'))
REPORTED=paged()
archive=f'''<main id="main"><div class="container"><section class="page-intro"><div class="breadcrumbs"><a href="../index.html">Home</a> / <a href="../impact.html">Impact</a> / Distribution reports</div><p class="eyebrow">{min(r["year"] for r in REPORTED)}–{max(r["year"] for r in REPORTED)} · Six reports</p><h1>Distribution reports.</h1><p>What families received, the amounts recorded and the source of each figure. Each report links to, or shows, its original account.</p></section><h2 class="sr-only">Reports</h2><div class="report-list">{''.join(row(r) for r in REPORTED)}</div><section class="other-years-section" aria-labelledby="other-years-title"><h2 id="other-years-title">Other years</h2>{other_years()}</section><div class="archive-bottom" style="margin-bottom:70px"><p>Read the six summaries offline.</p><a class="text-link" href="../downloads/dost-report-archive.zip" download>Download the summaries (ZIP) <span aria-hidden="true">↓</span></a></div></div>{cta("../")}</main>'''
(ROOT/'reports/index.html').write_text(page('Distribution reports',archive,'../',description='Six Dost distribution reports from 2018 to 2025: what was sent, what families in Afghanistan received, and the source of each figure.',path='reports/index.html',current='impact'))
for position,r in enumerate(REPORTED):
 metric_block=f'<div class="article-stats">{metrics(r)}</div>' if r.get('metrics') else ''
 fact_block=facts_list(r['facts'],f'{r["year"]} at a glance') if r.get('facts') else ''
 split=breakdown(r['breakdown']) if r.get('breakdown') else ''
 newer=REPORTED[position-1] if position else None
 older=REPORTED[position+1] if position+1<len(REPORTED) else None
 neighbours='<nav class="year-nav" aria-label="Other reports">'+(f'<a href="{older["year"]}.html"><span>← Earlier</span>{older["year"]} · {e(older["title"])}</a>' if older else '<span></span>')+(f'<a class="year-next" href="{newer["year"]}.html"><span>Later →</span>{newer["year"]} · {e(newer["title"])}</a>' if newer else '<span></span>')+'</nav>'
 paragraphs=''.join(f'<p>{e(x)}</p>' for x in r.get('paragraphs',[r['description']]))
 source=record_sources(r)
 if r.get('pdf'):
  source=f'<div class="source-box"><p>Annual report · PDF</p><a class="text-link" href="../{e(r["pdf"])}" download>Download the {r["year"]} report ↓</a></div>'+ (source if r.get('source') else '')
 note=f'<p class="article-note">{e(r["note"])}</p>' if r.get('note') else ''
 body=f'''<main id="main"><article class="container article"><section class="page-intro"><div class="breadcrumbs"><a href="../index.html">Home</a> / <a href="index.html">Distribution reports</a> / {r['year']}</div><p class="eyebrow">{r['year']} · {e(r['label'])}</p><h1>{e(r['title'])}</h1><p>{e(r['description'])}</p></section>{metric_block}{fact_block}<div class="article-body"><h2>Report summary</h2>{paragraphs}{split}{record_sections(r)}{note}</div>{record_evidence(r,'../')}{source}<div class="actions"><button class="button outline" data-print>Print / Save as PDF <span aria-hidden="true">↓</span></button><a class="text-link" href="index.html">← All reports</a></div>{neighbours}</article>{cta("../")}</main>'''
 (ROOT/f'reports/{r["year"]}.html').write_text(page(f'{r["year"]} · {r["title"]}',body,'../',r['description'],path=f'reports/{r["year"]}.html',current='impact'))
contact=f'''<main id="main"><div class="container"><section class="page-intro"><div class="breadcrumbs"><a href="index.html">Home</a> / Contact</div><p class="eyebrow">Contact Dost</p><h1>Talk to us.</h1><p>Questions about a report, a donation receipt, employer matching or anything else on this site.</p></section><div class="contact-grid"><section class="contact-card" aria-labelledby="contact-email-heading"><p class="eyebrow">The Dost team</p><h2 id="contact-email-heading">Get in touch.</h2><a class="contact-email" href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a><p>Write to Sara Daqiq, Executive Director, and the Dost team.</p><a class="button" href="mailto:{CONTACT_EMAIL}">Email the team {ARROW}</a><dl class="contact-identity"><div><dt>Organization</dt><dd>Dost, a 501(c)(3) public charity</dd></div><div><dt>EIN</dt><dd>{EIN}</dd></div><div><dt>Based in</dt><dd>{e(ORG["city"])}</dd></div></dl></section><div class="contact-copy"><h2>How we can help.</h2><details open><summary>Donation receipts</summary><p>Givebutter, our donation platform, emails a receipt when your gift goes through. For a copy, include the date of your gift and the email address you used. Please do not send payment-card details.</p></details><details><summary>Employer matching</summary><p>Your employer’s portal will ask for our legal name and EIN: Dost, {EIN}. If you cannot find us there, write to us and we will help.</p></details><details><summary>Questions about a report</summary><p>Tell us the year and the figure you are asking about, and we will point you to its source.</p></details><details><summary>A correction, or a photograph that should come down</summary><p>If something on this site is wrong, or a photograph should be removed, tell us and we will fix it.</p></details><p>For how we handle information, see <a href="privacy.html">privacy and protection</a>. For our legal status and documents, see <a href="accountability.html">accountability</a>.</p></div></div></div></main>'''
(ROOT/'contact.html').write_text(page('Contact',contact,description='Write to the Dost team about a report, a donation receipt, employer matching or a correction.',path='contact.html',current='contact'))
privacy=f'''<main id="main"><div class="container privacy"><section class="page-intro"><div class="breadcrumbs"><a href="index.html">Home</a> / Privacy and protection</div><p class="eyebrow">Privacy &amp; protection</p><h1>Protecting people<br>and information.</h1><p>How Dost protects the families it supports, and what this website does with your information.</p></section><h2>The families we support</h2><p>The reports on this site say what families received, not who they are. We leave out names and personal details, and describe support by kind and by place.</p><h2>Photographs</h2><p>The field photographs on this site were taken at food distributions in Afghanistan. If a photograph should come down, write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a> and we will remove it.</p><h2>Donations</h2><p>Donations are made through Givebutter. Your payment details are entered into Givebutter’s form and are not stored on this website. See <a href="https://givebutter.com/privacy">Givebutter’s privacy policy</a>.</p><h2>Contact messages</h2><p>This website has no contact form. When you email <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>, Dost receives your email address and whatever you choose to include. We use it to answer you.</p><h2>This website</h2><p>This site does not use analytics or advertising trackers. The donation page loads Givebutter’s form, which may set cookies under Givebutter’s privacy policy. Reports link to their original accounts on Medium, which has its own privacy practices.</p><h2>Questions</h2><p>Write to us through the <a href="contact.html">contact page</a>.</p></div></main>'''
(ROOT/'privacy.html').write_text(page('Privacy and protection',privacy,description='How Dost protects the families it supports, and what this website does with donor and visitor information.',path='privacy.html'))

# Load Givebutter only on the dedicated donation page, once per document.
widget_script=f'<script async src="{e(GIVEBUTTER_SCRIPT)}"></script>'
(ROOT/'donate.html').write_text(page('Donate',fill('content/donate.html'),description='Give once or monthly to Dost, a 501(c)(3) public charity. A penny in, a penny out: our goal is that 100% of what you give goes to families in Afghanistan.',extra_head=widget_script,path='donate.html'))

missing=f'''<main id="main"><div class="container"><section class="page-intro"><p class="eyebrow">Page not found</p><h1>This page isn’t here.</h1><p>The address may have changed when the site was reorganized. These are the places most people are looking for.</p><div class="actions"><a class="button" href="index.html">Go to the homepage {ARROW}</a><a class="text-link" href="reports/index.html">Distribution reports <span aria-hidden="true">→</span></a><a class="text-link" href="accountability.html">Accountability <span aria-hidden="true">→</span></a><a class="text-link" href="contact.html">Contact <span aria-hidden="true">→</span></a></div></section></div></main>'''
(ROOT/'404.html').write_text(page('Page not found',missing,extra_head='<base href="/">',path='404.html',index=False))
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f' <url><loc>{url}</loc></url>\n' for url in PAGES)+'</urlset>\n')
(ROOT/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n')
(ROOT/'assets/favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#203f34"/><text x="16" y="49" font-family="Georgia,serif" font-size="54" fill="#f8f7f1">d</text></svg>')
# A self-contained public summary archive of the six distribution reports.
summary_css='body{max-width:780px;margin:50px auto;padding:0 24px;font:17px/1.7 system-ui,sans-serif;color:#203f34;background:#f8f7f1}h1,h2{font-family:Georgia,serif;line-height:1.2}h1{font-size:42px}a{color:inherit}li{margin:12px 0}.note{padding:18px;background:#e7ecdf;font-size:14px}footer{border-top:1px solid #d9ded4;margin-top:30px;padding-top:20px;font-size:13px}'
summary_css+='img{max-width:100%;height:auto}figure{margin:18px 0}figcaption{font-size:13px;color:#4f5b52}table{width:100%;border-collapse:collapse;font-size:14px}th,td{border-bottom:1px solid #d9ded4;padding:12px 8px;text-align:left}th{font-weight:600}.record-sources h2,.record-evidence h2{font-size:24px}.record-sources>div{margin:18px 0}.sr-only{position:absolute;clip:rect(0,0,0,0);width:1px;height:1px;overflow:hidden}'
identity=f'Dost is a 501(c)(3) public charity, EIN {EIN}, based in {ORG["city"]}.'
with zipfile.ZipFile(ROOT/'downloads/dost-report-archive.zip','w',zipfile.ZIP_DEFLATED) as archive_zip:
 links=[]
 for r in REPORTED:
  year=r['year'];links.append(f'<li><a href="{year}/summary.html">{year} — {e(r["title"])}</a></li>')
  stats=''.join(f'<li><strong>{e(v)}</strong> — {e(l)}</li>' for v,l in r.get('metrics',[]))
  text=''.join(f'<p>{e(x)}</p>' for x in r.get('paragraphs',[r['description']]))+record_sections(r)
  offline_evidence=[]
  for item in r.get('evidence',[]):
   evidence_name='records/'+Path(item['src']).name
   archive_zip.write(ROOT/item['src'],f'dost-report-archive/{year}/{evidence_name}')
   offline_evidence.append(dict(item,src=evidence_name))
  text+=record_evidence({'evidence':offline_evidence})
  src=record_sources(r)
  if r.get('pdf'):
   archive_zip.write(ROOT/r['pdf'],f'dost-report-archive/{year}/report.pdf')
   src='<p><a href="report.pdf">Download the annual report PDF (available offline)</a></p>'+src
  note=f'<p class="note">{e(r["note"])}</p>' if r.get('note') else ''
  doc=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dost · {year}</title><style>{summary_css}</style><body><a href="../START-HERE.html">← All reports</a><p>DOST / {year} / {e(r["label"])}</p><h1>{e(r["title"])}</h1><ul>{stats}</ul>{text}{note}{src}<footer>{identity} This is a summary of the linked report. Use your browser’s Print command to save a PDF.</footer></body></html>'
  archive_zip.writestr(f'dost-report-archive/{year}/summary.html',doc)
 archive_zip.writestr('dost-report-archive/START-HERE.html',f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dost distribution reports</title><style>{summary_css}</style><body><p>DOST / DISTRIBUTION REPORTS</p><h1>Distribution report summaries</h1><p>Open any year below. These summaries work offline; the links to original reports need an internet connection.</p><ul>{"".join(links)}</ul><footer>{identity} {SITE_URL}</footer></body></html>')
print(f'Built home, work, impact, accountability and about pages, {len(REPORTED)} report pages, {len(AREAS)} area pages, {len(TEAM)} team profiles, contact, privacy, donation and not-found pages, sitemap, and the offline summary ZIP.')
