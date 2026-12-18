#!/usr/bin/env python3
"""Server di prova che imita lo script Google (server-google/Code.gs).

SOLO PER PROVE SUL PROPRIO COMPUTER: nessuna cifratura, un file di dati locale.
Risponde come Apps Script: sempre codice 200 con JSON, errori come {"ok":false,"errore":...}.

Avvio:   ERS_KEY=una-chiave-lunga python3 server.py [porta]
POST /                    un risultato anonimo (testo JSON)
GET  /?chiave=...         tutti i risultati
"""
import json, os, re, sys, random
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

KEY = os.environ.get('ERS_KEY', '')
DIR = os.path.dirname(os.path.abspath(__file__))
FILE = os.environ.get('ERS_FILE', os.path.join(DIR, 'risultati.jsonl'))
MAX = 40000
VIETATI = {'nome', 'cognome', 'squadra', 'email', 'telefono', 'ricevuto', 'controllo', 'informativa'}


def rows():
    out = []
    if os.path.exists(FILE):
        for line in open(FILE, encoding='utf8'):
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


class H(BaseHTTPRequestHandler):
    def _json(self, o):
        body = json.dumps(o, ensure_ascii=False).encode('utf8')
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        # Apps Script non risponde alle richieste preliminari: qui le rifiutiamo allo stesso modo
        self.send_response(405)
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n <= 0 or n > MAX:
            return self._json({'ok': False, 'errore': 'formato'})
        try:
            d = json.loads(self.rfile.read(n).decode('utf8'))
            assert isinstance(d, dict)
        except Exception:
            return self._json({'ok': False, 'errore': 'formato'})
        if not isinstance(d.get('id'), str) or not re.fullmatch(r'[A-Za-z0-9_-]{4,40}', d['id']):
            return self._json({'ok': False, 'errore': 'formato'})
        if d.get('corso') == 'prova libera':
            return self._json({'ok': False, 'errore': 'prova libera'})
        old = rows()
        if any(r.get('id') == d['id'] for r in old):
            return self._json({'ok': True, 'doppione': True})
        r = {}
        for k, v in d.items():
            if len(r) >= 300 or not re.fullmatch(r'[a-z0-9_]{1,40}', str(k)) or k in VIETATI:
                continue
            r[k] = v if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v)[:80]
        r['data_ora'] = str(d.get('data_ora', ''))[:10]
        # come lo script Google: la riga va in una posizione a caso
        old.insert(random.randint(0, len(old)), r)
        with open(FILE, 'w', encoding='utf8') as f:
            for x in old:
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
        self._json({'ok': True})

    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        if not KEY or q.get('chiave', [''])[0] != KEY:
            return self._json({'ok': False, 'errore': 'chiave'})
        self._json(rows())

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    if not KEY:
        print('Imposta ERS_KEY: senza chiave nessuno puo\' leggere i risultati.')
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8770
    print('In ascolto sulla porta', port, '- dati in', FILE)
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
