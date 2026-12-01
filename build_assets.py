from docx import Document
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches as PI, Pt as PPT
from pptx.dml.color import RGBColor as PRGB
from pathlib import Path
root=Path(__file__).resolve().parent
# Word report
D=Document(); sec=D.sections[0]; sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.7); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
D.styles['Normal'].font.name='Aptos'; D.styles['Normal'].font.size=Pt(10)
D.styles['Title'].font.color.rgb=RGBColor(30,110,78)
p=D.add_paragraph(); p.alignment=1; r=p.add_run('ABUJA SMART TRAFFIC\n& CONGESTION SYSTEM'); r.bold=True; r.font.size=Pt(26); r.font.color.rgb=RGBColor(30,110,78)
p=D.add_paragraph();p.alignment=1;p.add_run('Project Documentation · Interface & Full-stack Prototype').italic=True
D.add_paragraph('A web-based mobility intelligence prototype for journey planning, route alternatives, road-incident reporting and route alerts across Abuja and the Federal Capital Territory.')
def h(s):D.add_heading(s,level=1)
h('1. Problem statement');D.add_paragraph('Road users in Abuja can encounter congestion, temporary closures, accidents and hazards that disrupt journeys. This project provides a map-based interface for comparing driving paths and sharing reports about road conditions.')
h('2. Aim and objectives');D.add_paragraph('Aim: build a route-aware traffic reporting prototype for Abuja/FCT. Objectives:')
for x in ['Display an interactive Abuja map.','Search and select origin and destination locations.','Retrieve driving alternatives where the routing service provides them.','Display community reports for congestion, blockages, closures and hazards.','Assess route options against submitted reports.','Warn users when newly submitted incidents are near their selected route.'] : D.add_paragraph(x,style='List Bullet')
h('3. System architecture');D.add_paragraph('Frontend: HTML, CSS, JavaScript and Leaflet. Backend: Flask REST API. Data storage: SQLite. External services: OpenStreetMap tiles, Nominatim geocoding and OSRM routing. The frontend requests geocoding and route information from Flask; Flask stores reports and requests routing/geocoding services.')
h('4. Features');
for x in ['Dark, technical interface with map overlays and route cards.','Origin/destination autocomplete bounded to an approximate Abuja/FCT viewbox.','Route alternatives with estimated distance and duration.','Incident reporting from a map click to populate coordinates.','Incident categories: congested, blocked, unavailable and hazard.','Incident-aware route scoring and status.','Incident refresh every 15 seconds and browser notifications where permission is granted.'] : D.add_paragraph(x,style='List Bullet')
h('5. Technology stack');t=D.add_table(rows=1,cols=2);t.style='Light Shading Accent 1';t.rows[0].cells[0].text='Component';t.rows[0].cells[1].text='Technology'
for a,b in [('Frontend','HTML · CSS · JavaScript'),('Map','Leaflet · OpenStreetMap'),('Backend','Python · Flask'),('Storage','SQLite'),('Geocoding','Nominatim'),('Routing','OSRM')]:c=t.add_row().cells;c[0].text=a;c[1].text=b
h('6. User workflow');
for x in ['Search an origin and choose a suggestion.','Search a destination and choose a suggestion.','Request routes; the backend fetches OSRM alternatives.','Routes are assessed against active incident reports.','Select an option to highlight it on the map.','Submit a new report by clicking its location and completing the form.','The interface polls incident reports and warns about new nearby route reports.'] : D.add_paragraph(x,style='List Number')
h('7. Run locally');D.add_paragraph('Install Python 3.10+, create a virtual environment, run pip install -r requirements.txt, then python app.py. Visit http://127.0.0.1:5000. Windows activation: .venv\\Scripts\\activate. macOS/Linux activation: source .venv/bin/activate.')
h('8. API');
for x in ['GET /api/health','GET /api/geocode?q=Gwarinpa','GET /api/route?start_lat=9.08&start_lon=7.40&end_lat=9.06&end_lon=7.49','GET /api/incidents (active); GET /api/incidents?all=1 (all)','POST /api/incidents with title, category, latitude, longitude and optional severity/description','PATCH /api/incidents/<id> with active:false to resolve'] : D.add_paragraph(x,style='List Bullet')
h('9. Accuracy and deployment limitations');D.add_paragraph('This prototype does not connect to an official live Abuja traffic feed. Road conditions are based on community reports and demo seed data. OSRM duration is a routing estimate, not a live congestion-aware ETA. Reports can be incorrect or stale. Public OSM, Nominatim and OSRM endpoints are best-effort and are not intended for high-volume production use. Before production, integrate licensed traffic data; add authentication, moderation, rate limits, incident expiry, map-matched road segments, secure deployment, monitoring and backups.')
h('10. Data attribution');D.add_paragraph('OpenStreetMap contributors provide map data and tiles; Nominatim provides place search; OSRM provides route calculation. Follow each service’s usage policy and attribution requirements.')
D.save(root/'Abuja_Smart_Traffic_Project_Documentation.docx')
# PPT
prs=Presentation();prs.slide_width=PI(13.333);prs.slide_height=PI(7.5)
def bg(slide,col=(8,17,14)):
 s=slide.shapes.add_shape(1,0,0,prs.slide_width,prs.slide_height);s.fill.solid();s.fill.fore_color.rgb=PRGB(*col);s.line.fill.background();slide.shapes._spTree.remove(s._element);slide.shapes._spTree.insert(2,s._element)
def txt(sl,x,y,w,h,text,size=22,color=(225,240,230),bold=False):
 box=sl.shapes.add_textbox(PI(x),PI(y),PI(w),PI(h));box.text_frame.word_wrap=True;box.text_frame.text=text
 for para in box.text_frame.paragraphs:
  for run in para.runs:run.font.name='Aptos';run.font.size=PPT(size);run.font.bold=bold;run.font.color.rgb=PRGB(*color)
 return box
def slide(title,sub=None):
 s=prs.slides.add_slide(prs.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=PRGB(10,20,16);txt(s,.7,.4,12,.6,title,27,(170,240,193),True)
 if sub:txt(s,.72,1.02,11,.45,sub,11,(130,155,140))
 return s
s=prs.slides.add_slide(prs.slide_layouts[6]);bg(s);txt(s,.9,1.15,11,.4,'FCT MOBILITY INTELLIGENCE',13,(205,244,125),True);txt(s,.9,2.05,11.5,1.6,'ABUJA SMART TRAFFIC\n& CONGESTION SYSTEM',34,(240,250,243),True);txt(s,.95,4.1,10,.8,'Sophisticated route planning. Community road reports. Timely journey alerts.',20,(178,206,189));txt(s,.95,6.55,10,.35,'FULL-STACK WEB PROTOTYPE',10,(126,151,136),True)
s=slide('The challenge','Why traffic-aware journey planning matters');txt(s,.9,1.65,5.6,4.5,'• Congestion and closures make travel times unpredictable.\n\n• Accidents and hazards can disrupt familiar routes.\n\n• Drivers need actionable alternative paths and updates.',18);txt(s,7,1.7,5.2,3.8,'01  Uncertain travel\n\n02  Limited incident visibility\n\n03  Need for quick alternatives',20,(210,232,218),True)
s=slide('Project aim & objectives');txt(s,.9,1.5,11.5,.85,'Aim: build a route-aware traffic reporting prototype for Abuja/FCT.',21,(220,245,230),True);txt(s,1.0,2.7,11,3.8,'• Search journey origins and destinations.\n• Retrieve alternative driving paths.\n• Display congestion, blockage, closure and hazard reports.\n• Assess route exposure to reports.\n• Alert users about newly submitted reports affecting a selected path.',18)
s=slide('Architecture overview','A web interface connected to a Flask API and external map services');txt(s,1.15,1.5,10.9,4.5,'WEB UI  →  HTML · CSS · JavaScript · Leaflet\n\nAPI LAYER  →  Python Flask REST endpoints\n\nINCIDENT STORE  →  SQLite reports & active status\n\nMAP SERVICES  →  OpenStreetMap · Nominatim · OSRM',18,(225,240,230),True)
s=slide('Key features');txt(s,.95,1.5,11.4,5,'Journey planner — Abuja origin and destination search.\n\nRoute alternatives — estimated distance and duration.\n\nIncident reporting — congestion, blockage, closure or hazard.\n\nRoute status — evaluate route proximity to reports.\n\nNotifications — warn about updates affecting a selected path.',17)
s=slide('User workflow');txt(s,.95,1.5,11.3,5.2,'1. Select origin and destination.\n\n2. Flask requests route alternatives from OSRM.\n\n3. Backend compares route geometry with active reports.\n\n4. Routes are ranked by estimated duration plus incident penalty.\n\n5. User selects and views a path.\n\n6. Community reports refresh and trigger warnings.',17)
s=slide('Technology stack');txt(s,1.1,1.4,10.8,5.2,'Frontend  ·  HTML, CSS, JavaScript, Leaflet\n\nBackend  ·  Python Flask\n\nDatabase  ·  SQLite\n\nMap  ·  OpenStreetMap\n\nGeocoding  ·  Nominatim\n\nRouting  ·  OSRM',18)
s=slide('Prototype limits & responsible use');txt(s,.9,1.5,11.4,5.2,'• No official real-time Abuja traffic feed is connected.\n\n• Conditions come from community/demo reports.\n\n• OSRM duration is an estimate, not a congestion-aware ETA.\n\n• Reports may be inaccurate; users should verify conditions.\n\n• Public service endpoints are best-effort, not production infrastructure.',17)
s=slide('Next development phase');txt(s,.9,1.5,11.3,5,'• Integrate a licensed real-time traffic feed.\n\n• Add verified feeds and report moderation.\n\n• Confidence scoring, duplicate detection and automatic expiry.\n\n• User accounts, saved journeys and push alerts.\n\n• Secure production deployment, monitoring and backups.',17)
s=prs.slides.add_slide(prs.slide_layouts[6]);bg(s);txt(s,.9,2.1,11,1,'THANK YOU',36,(242,250,244),True);txt(s,.95,3.35,10.7,.7,'Abuja roads, better-informed journeys.',22,(205,244,125));txt(s,.95,6.5,10,.3,'ABUJA SMART TRAFFIC & CONGESTION SYSTEM',10,(126,151,136),True)
prs.save(root/'Abuja_Smart_Traffic_Presentation.pptx')
