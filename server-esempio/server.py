#!/usr/bin/env python3
"""Server di prova che imita lo script Google (server-google/Code.gs).

SOLO PER PROVE SUL PROPRIO COMPUTER: nessuna cifratura, un file di dati locale.
Risponde come Apps Script: sempre codice 200 con JSON, errori come {"ok":false,"errore":...}.

Avvio:   ERS_KEY=una-chiave-lunga python3 server.py [porta]
POST /                    un risultato (testo JSON) oppure {"azione":"codici",...}
GET  /?chiave=...         tutti i risultati
"""
import json, os, re, sys, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

KEY = os.environ.get('ERS_KEY', '')
DIR = os.path.dirname(os.path.abspath(__file__))
FILE = os.environ.get('ERS_FILE', os.path.join(DIR, 'risultati.jsonl'))
CODES = os.environ.get('ERS_CODES', os.path.join(DIR, 'codici.json'))
MAX = 20000
ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


def code_ok(c):
    m = re.fullmatch(r'([A-Z0-9]{2,10})-([A-HJ-NP-Z2-9]{4})([A-HJ-NP-Z2-9])', c or '')
    if not m:
        return False
    b = m.group(1) + '-' + m.group(2)
    return ABC[sum((i + 1) * ord(ch) for i, ch in enumerate(b)) % 32] == m.group(3)


def rows():
    out = []
    if os.path.exists(FILE):
        for line in open(FILE, encoding='utf8'):
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def codes():
    if not os.path.exists(CODES):
        return None
    d = json.load(open(CODES, encoding='utf8'))
    return d or None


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
        if d.get('azione') == 'codici':
            if not KEY or d.get('chiave') != KEY:
                return self._json({'ok': False, 'errore': 'chiave'})
            reg = codes() or {}
            new = 0
            for c in (d.get('codici') or [])[:500]:
                c = str(c).upper()
                if code_ok(c) and c not in reg:
                    reg[c] = str(d.get('corso', ''))[:40]
                    new += 1
            json.dump(reg, open(CODES, 'w', encoding='utf8'))
            return self._json({'ok': True, 'n': new})
        if not isinstance(d.get('id'), str) or not re.fullmatch(r'[A-Za-z0-9_-]{4,40}', d['id']):
            return self._json({'ok': False, 'errore': 'formato'})
        old = rows()
        if any(r.get('id') == d['id'] for r in old):
            return self._json({'ok': True, 'doppione': True})
        sq = str(d.get('squadra') or '').upper()
        ctl = ''
        if not sq:
            ctl = 'senza codice'
        elif not code_ok(sq):
            ctl = 'codice non valido'
        elif any(str(r.get('squadra', '')).upper() == sq for r in old):
            ctl = 'codice già usato'
        else:
            reg = codes()
            if reg is not None and sq not in reg:
                ctl = 'codice non registrato'
        r = {str(k)[:40]: (v if isinstance(v, (int, float)) else str(v)[:200]) for k, v in list(d.items())[:120]}
        r['ricevuto'] = datetime.datetime.utcnow().isoformat() + 'Z'
        r['controllo'] = ctl
        with open(FILE, 'a', encoding='utf8') as f:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
        self._json({'ok': True, 'controllo': ctl})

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
