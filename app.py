import os, math, sqlite3
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template, request
import requests

ROOT = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(ROOT, 'traffic.db')
OSRM_URL = os.getenv('OSRM_URL', 'https://router.project-osrm.org')
NOMINATIM_URL = os.getenv('NOMINATIM_URL', 'https://nominatim.openstreetmap.org')
ABUJA_VIEWBOX = '7.0,9.3,7.7,8.8'
app = Flask(__name__)

def connect():
    c = sqlite3.connect(DB_PATH); c.row_factory = sqlite3.Row; return c

def init_db():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT DEFAULT '',
            category TEXT NOT NULL CHECK(category IN ('blocked','congested','unavailable','hazard')),
            latitude REAL NOT NULL, longitude REAL NOT NULL, severity INTEGER NOT NULL DEFAULT 2,
            active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)''')
        c.execute('CREATE INDEX IF NOT EXISTS incidents_active_idx ON incidents(active)')
        if c.execute('SELECT COUNT(*) FROM incidents').fetchone()[0] == 0 and os.getenv('SEED_DEMO_INCIDENTS','1') == '1':
            now=datetime.now(timezone.utc).isoformat()
            demo=[('DEMO • Wuse traffic report','Sample report only. Not a verified live condition.','congested',9.0765,7.4698,2),
                  ('DEMO • Temporary obstruction','Sample report only. Not a verified live condition.','blocked',9.0570,7.4950,3)]
            c.executemany('INSERT INTO incidents(title,description,category,latitude,longitude,severity,active,created_at,updated_at) VALUES(?,?,?,?,?,?,1,?,?)',[(a,b,d,e,f,g,now,now) for a,b,d,e,f,g in demo]
)

def incidents(active=True):
    with connect() as c:
        q='SELECT * FROM incidents'+(' WHERE active=1' if active else '')+' ORDER BY updated_at DESC'
        return [dict(x) for x in c.execute(q)]

def distance_m(lat1,lon1,lat2,lon2):
    r=6371000; p1,p2=math.radians(lat1),math.radians(lat2); dp=math.radians(lat2-lat1); dl=math.radians(lon2-lon1)
    a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*r*math.asin(math.sqrt(a))

def near_route(incident,coords,limit=160):
    return min((distance_m(incident['latitude'],incident['longitude'],xy[1],xy[0]) for xy in coords),default=1e9)<limit

@app.get('/')
def index(): return render_template('index.html')
@app.get('/api/health')
def health(): return jsonify({'status':'ok','name':'Abuja Smart Traffic API'})
@app.get('/api/incidents')
def list_incidents(): return jsonify(incidents(active=request.args.get('all')!='1'))
@app.post('/api/incidents')
def report_incident():
    d=request.get_json(silent=True) or {}
    if any(k not in d for k in ('title','category','latitude','longitude')): return jsonify(error='title, category, latitude and longitude are required'),400
    if d['category'] not in ('blocked','congested','unavailable','hazard'): return jsonify(error='Invalid category'),400
    try: lat,lon=float(d['latitude']),float(d['longitude']); severity=max(1,min(3,int(d.get('severity',2))))
    except (ValueError,TypeError): return jsonify(error='Coordinates/severity must be numeric'),400
    if not (8.75<=lat<=9.35 and 6.85<=lon<=7.75): return jsonify(error='Location is outside configured Abuja/FCT bounds'),400
    now=datetime.now(timezone.utc).isoformat()
    with connect() as c:
        cur=c.execute('INSERT INTO incidents(title,description,category,latitude,longitude,severity,active,created_at,updated_at) VALUES(?,?,?,?,?,?,1,?,?)',(str(d['title'])[:120],str(d.get('description',''))[:500],d['category'],lat,lon,severity,now,now))
        ident=cur.lastrowid
    return jsonify(next(x for x in incidents() if x['id']==ident)),201
@app.patch('/api/incidents/<int:ident>')
def resolve_incident(ident):
    d=request.get_json(silent=True) or {}
    if 'active' not in d: return jsonify(error='Provide active: true or false'),400
    with connect() as c: cur=c.execute('UPDATE incidents SET active=?,updated_at=? WHERE id=?',(1 if d['active'] else 0,datetime.now(timezone.utc).isoformat(),ident))
    if cur.rowcount==0: return jsonify(error='Incident not found'),404
    return jsonify(id=ident,active=bool(d['active']))
@app.get('/api/geocode')
def geocode():
    q=request.args.get('q','').strip()
    if len(q)<3: return jsonify(error='Search must contain at least 3 characters'),400
    try:
        r=requests.get(NOMINATIM_URL+'/search',params={'q':q+', Abuja, Nigeria','format':'jsonv2','limit':5,'viewbox':ABUJA_VIEWBOX,'bounded':1},headers={'User-Agent':'AbujaSmartTraffic/1.0'},timeout=12); r.raise_for_status()
        return jsonify([{'name':v.get('display_name'),'latitude':float(v['lat']),'longitude':float(v['lon'])} for v in r.json()])
    except requests.RequestException as e: return jsonify(error='Geocoding service temporarily unavailable'),502
@app.get('/api/route')
def route():
    try: a=(float(request.args['start_lat']),float(request.args['start_lon'])); b=(float(request.args['end_lat']),float(request.args['end_lon']))
    except (KeyError,ValueError,TypeError): return jsonify(error='Provide start_lat, start_lon, end_lat and end_lon'),400
    coord=f'{a[1]},{a[0]};{b[1]},{b[0]}'
    try:
        r=requests.get(f'{OSRM_URL}/route/v1/driving/{coord}',params={'overview':'full','geometries':'geojson','alternatives':'3','steps':'true'},timeout=20);r.raise_for_status();data=r.json()
        if data.get('code')!='Ok' or not data.get('routes'): return jsonify(error='No route found'),404
    except requests.RequestException: return jsonify(error='Routing service temporarily unavailable'),502
    reports=incidents();out=[]
    for n,item in enumerate(data['routes']):
        geom=item['geometry']; coords=geom['coordinates']; near=[x for x in reports if near_route(x,coords)]; blocked=[x for x in near if x['category'] in ('blocked','unavailable')]; jam=[x for x in near if x['category']=='congested']
        penalty=sum(95000 if x['category'] in ('blocked','unavailable') else 16000*x['severity'] for x in near)
        state='unavailable' if blocked else ('congested' if jam else 'clear')
        out.append({'id':n+1,'distance_km':round(item['distance']/1000,2),'duration_min':round(item['duration']/60,1),'status':state,'incidents':near,'score':item['duration']+penalty,'geometry':geom,'steps':[s.get('name') for leg in item.get('legs',[]) for s in leg.get('steps',[]) if s.get('name')]})
    out.sort(key=lambda x:x['score'])
    for i,x in enumerate(out): x['recommended']=i==0 and x['status']=='clear'; x.pop('score',None)
    return jsonify(routes=out,checked_at=datetime.now(timezone.utc).isoformat(),notice='Reports are community/demo data, not an official live traffic feed.')

if __name__=='__main__':
    init_db(); app.run(host='0.0.0.0',port=int(os.getenv('PORT',5000)),debug=os.getenv('FLASK_DEBUG','1')=='1')
