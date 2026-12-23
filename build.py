import json, pathlib, datetime as dt, xml.etree.ElementTree as ET
from email.utils import format_datetime
R=pathlib.Path(__file__).resolve().parent
# 30 publisher pages and 20 official Punch category pages = 50 source pages.
publishers=[
('Vanguard','https://www.vanguardngr.com/','https://www.vanguardngr.com/feed/'),
('Premium Times','https://www.premiumtimesng.com/','https://www.premiumtimesng.com/feed'),
('The Guardian Nigeria','https://guardian.ng/','https://guardian.ng/feed/'),
('Daily Post','https://dailypost.ng/','https://dailypost.ng/feed/'),
('PM News','https://pmnewsnigeria.com/','https://pmnewsnigeria.com/feed/'),
('The Nation','https://thenationonlineng.net/','https://thenationonlineng.net/feed/'),
('Nigerian Tribune','https://tribuneonlineng.com/','https://tribuneonlineng.com/feed/'),
('BusinessDay','https://businessday.ng/','https://businessday.ng/feed/'),
('Legit.ng','https://www.legit.ng/','https://www.legit.ng/rss/all.rss'),
('Sahara Reporters','https://saharareporters.com/','http://saharareporters.com/feeds/latest/feed'),
('Information Nigeria','https://www.informationng.com/','https://www.informationng.com/feed'),
('Nigerian Eye','https://www.nigerianeye.com/','https://www.nigerianeye.com/feeds/posts/default'),
('Linda Ikeji Blog','https://www.lindaikejisblog.com/','https://www.lindaikejisblog.com/feed'),
('BellaNaija','https://www.bellanaija.com/','https://www.bellanaija.com/feed'),
('Naija News','https://www.naijanews.com/','https://www.naijanews.com/feed'),
('Channels Television','https://www.channelstv.com/',None),
('TheCable','https://www.thecable.ng/',None),
('Daily Trust','https://dailytrust.com/',None),
('THISDAY','https://www.thisdaylive.com/',None),
('Leadership','https://leadership.ng/',None),
('Blueprint','https://blueprint.ng/',None),
('Nairametrics','https://nairametrics.com/',None),
('TechCabal','https://techcabal.com/',None),
('Techpoint Africa','https://techpoint.africa/',None),
('The ICIR','https://www.icirnigeria.org/',None),
('Ripples Nigeria','https://www.ripplesnigeria.com/',None),
('TVC News','https://www.tvcnews.tv/',None),
('The Sun Nigeria','https://thesun.ng/',None),
('Complete Sports','https://www.completesports.com/',None),
('Arise News','https://www.arise.tv/',None),
]
categories=[('Latest News','latest_news'),('Featured','featured'),('Metro Plus','metro_plus'),('Politics','politics'),('Business','business'),('Education','education'),('Sports','sports'),('Technology','technology'),('Entertainment','entertainment'),('Health','health'),('Healthwise','healthwise'),('Opinion','opinion'),('Editorial','editorial'),('Columns','columns'),('Interviews','interview'),('Special Features','special_feature'),('Videos','videos'),('Panorama','panorama'),('Interactive','interactive'),('Relationships','sex_and_relationship')]
sources=[{'name':n,'page':p,'feed':f} for n,p,f in publishers]
sources += [{'name':'Punch - '+n,'page':'https://rss.punchng.com/','feed':'https://rss.punchng.com/v1/category/'+slug} for n,slug in categories]
assert len(sources)==50
(R/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
# Initial, clearly labelled source-directory RSS, not simulated headlines.
rss=ET.Element('rss',version='2.0');ch=ET.SubElement(rss,'channel')
for k,v in {'title':'50 Nigerian News Pages - Source Directory (Initial Snapshot)','link':'https://rss.punchng.com/','description':'Initial source-directory entries, not current headlines. After deploying GitHub Actions, news items replace this directory as source feeds are fetched. Unverified sites may fail.','language':'en-ng','lastBuildDate':format_datetime(dt.datetime.now(dt.timezone.utc))}.items():ET.SubElement(ch,k).text=v
for s in sources:
 item=ET.SubElement(ch,'item')
 for k,v in {'title':'News source: '+s['name'],'link':s['page'],'description':'Source directory entry only; not a news article. Feed candidate: '+(s['feed'] or 'automatic discovery on update')}.items():ET.SubElement(item,k).text=v
 ET.SubElement(item,'guid',isPermaLink='false').text='source:'+s['name']
ET.indent(rss,space='  ');ET.ElementTree(rss).write(R/'docs/feed.xml',encoding='utf-8',xml_declaration=True)
print('Created',len(sources),'source entries')
