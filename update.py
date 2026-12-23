"""Refresh a combined RSS from 50 Nigerian publisher/category pages."""
import json, pathlib, concurrent.futures, datetime as dt, xml.etree.ElementTree as ET
from email.utils import format_datetime, parsedate_to_datetime
from urllib.parse import urljoin
import requests, feedparser
from bs4 import BeautifulSoup
R=pathlib.Path(__file__).resolve().parent
SOURCES=json.loads((R/'sources.json').read_text())
OUT=R/'docs/feed.xml'
HEADERS={'User-Agent':'Mozilla/5.0 (compatible; NigerianNewsRSS/1.0)'}

def read_feed(url):
    r=requests.get(url,headers=HEADERS,timeout=18)
    r.raise_for_status()
    parsed=feedparser.parse(r.content)
    if not parsed.entries:raise ValueError('No RSS/Atom entries')
    return parsed.entries

def get_entries(source):
    urls=[source['feed']] if source['feed'] else []
    if not urls:
        # A blocked homepage must not abort updates for the other sources.
        try:
            r=requests.get(source['page'],headers=HEADERS,timeout=18)
            r.raise_for_status()
            soup=BeautifulSoup(r.text,'html.parser')
            for tag in soup.select('link[rel="alternate"][type]'):
                if any(t in tag.get('type','') for t in ('rss','atom')) and tag.get('href'):
                    urls.append(urljoin(source['page'],tag['href']))
        except requests.RequestException as ex:
            last=f'Homepage unavailable: {ex}'
        urls.append(source['page'].rstrip('/')+'/feed/')
    for url in dict.fromkeys(urls):
        try:
            entries=read_feed(url)
            result=[]
            for e in entries[:20]:
                link=e.get('link','')
                if not link.startswith('http'):continue
                title=BeautifulSoup(e.get('title',''), 'html.parser').get_text(' ',strip=True)
                if not title:continue
                published=e.get('published_parsed') or e.get('updated_parsed')
                date=format_datetime(dt.datetime(*published[:6],tzinfo=dt.timezone.utc)) if published else ''
                result.append({'title':f'[{source["name"]}] {title}','link':link,'pubDate':date,'description':f'News from {source["name"]}. Read the original article at the publisher.'})
            if result:return source['name'],result,None
        except Exception as ex:last=str(ex)
    return source['name'],[],locals().get('last','No feed found')

def old_items():
    out={}
    if OUT.exists():
        for e in ET.parse(OUT).findall('./channel/item'):
            link=e.findtext('link')
            if link and (e.findtext('guid') or '').startswith('source:') is False:
                out[link]={k:e.findtext(k) or '' for k in ('title','link','pubDate','description')}
    return out

def stamp(row):
    try:return parsedate_to_datetime(row['pubDate']).timestamp()
    except Exception:return 0

if __name__=='__main__':
    all_items=old_items();report={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for name,items,error in pool.map(get_entries,SOURCES):
            report[name]={'articles':len(items),'error':error}
            for item in items:all_items[item['link']]=item
    if not all_items:
        (R/'status.json').write_text(json.dumps(report,indent=2)+'\n')
        print('No article feeds accessible; retaining initial source-directory snapshot')
        raise SystemExit(0)
    rss=ET.Element('rss',version='2.0');ch=ET.SubElement(rss,'channel')
    for k,v in {'title':'Nigerian News - 50 Source Pages','link':'https://www.vanguardngr.com/','description':'Independent aggregation of Nigerian publisher headlines. Not affiliated with publishers. Some sources may be unavailable.','language':'en-ng','lastBuildDate':format_datetime(dt.datetime.now(dt.timezone.utc))}.items():ET.SubElement(ch,k).text=v
    for row in sorted(all_items.values(),key=stamp,reverse=True)[:500]:
        item=ET.SubElement(ch,'item')
        for k in ('title','link','description','pubDate'):
            if row[k]:ET.SubElement(item,k).text=row[k]
        ET.SubElement(item,'guid',isPermaLink='true').text=row['link']
    ET.indent(rss,space='  ')
    ET.ElementTree(rss).write(OUT,encoding='utf-8',xml_declaration=True)
    (R/'status.json').write_text(json.dumps(report,indent=2)+'\n')
    print('News articles:',len(all_items),'Sources with results:',sum(bool(v['articles']) for v in report.values()),'/50')
