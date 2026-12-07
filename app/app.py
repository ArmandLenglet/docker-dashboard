import os, json, time, threading, queue
import docker
from flask import Flask, jsonify, Response, render_template

app = Flask(__name__)
client = docker.from_env()
HOST = os.environ.get('DASHBOARD_HOST', '')
SELF = os.environ.get('SELF_NAME', 'docker-dashboard')
SHOW_NO_PORT = os.environ.get('SHOW_NO_PORT', 'true').lower() == 'true'
subscribers = []
lock = threading.Lock()

def collect():
    items = []
    for c in client.containers.list(all=True):
        if c.name == SELF:
            continue
        labels = c.labels or {}
        if labels.get('dashboard.hide') == 'true':
            continue
        ports = []
        for cport, binds in (c.attrs['NetworkSettings'].get('Ports') or {}).items():
            for b in (binds or []):
                p = int(b['HostPort'])
                if p not in ports:
                    ports.append(p)
        if not ports and not SHOW_NO_PORT:
            continue
        ports.sort()
        url = labels.get('dashboard.url')
        if not url and ports:
            url = 'http://%s:%d' % (HOST or 'HOST', ports[0])
        tags = c.image.tags[0] if c.image.tags else c.attrs['Config']['Image']
        items.append({
            'name': labels.get('dashboard.name', c.name),
            'id': c.name,
            'icon': labels.get('dashboard.icon', '📦'),
            'image': tags,
            'status': c.status,
            'up': c.status == 'running',
            'ports': ports,
            'url': url,
        })
    items.sort(key=lambda x: (not x['up'], x['name'].lower()))
    return items

def watcher():
    while True:
        try:
            for ev in client.events(decode=True, filters={'type': 'container'}):
                if ev.get('Action', '').split(':')[0] in ('start','stop','die','destroy','create','rename','kill','pause','unpause','health_status'):
                    time.sleep(0.5)
                    with lock:
                        for q in subscribers:
                            q.put('update')
        except Exception:
            time.sleep(3)

threading.Thread(target=watcher, daemon=True).start()

@app.route('/')
def index():
    return render_template('index.html', host=HOST)

@app.route('/api/containers')
def api():
    return jsonify(collect())

@app.route('/events')
def events():
    q = queue.Queue()
    with lock:
        subscribers.append(q)
    def stream():
        try:
            yield 'data: hello\n\n'
            while True:
                try:
                    q.get(timeout=25)
                    yield 'data: update\n\n'
                except queue.Empty:
                    yield ': keepalive\n\n'
        finally:
            with lock:
                if q in subscribers:
                    subscribers.remove(q)
    return Response(stream(), mimetype='text/event-stream', headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})
