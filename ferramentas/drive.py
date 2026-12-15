"""Lê e baixa arquivos do Google Drive do usuário, pela API oficial do Drive. Só lê: não envia, não copia, não apaga.

Veio do `ferramentas/drive/drive_api.py` do repositório Canal-Teorias (06/12/2026), só com a parte de leitura.
Credenciais (o usuário põe no ambiente da nuvem; nunca no repositório nem no chat):
  GDRIVE_CLIENT_ID, GDRIVE_CLIENT_SECRET, GDRIVE_TOKEN

Uso:
  python3 -I ferramentas/drive.py conta                 -> a conta, o espaço e o escopo
  python3 -I ferramentas/drive.py listar ID_DA_PASTA    -> o que há na pasta (nome, tamanho, ID)
  python3 -I ferramentas/drive.py baixar ID SAIDA       -> baixa um arquivo pelo ID
"""
import json
import os
import sys
import urllib.parse
import urllib.request

import requests

PASTA_MIME = "application/vnd.google-apps.folder"
API = "https://www.googleapis.com/drive/v3/"


def token():
    corpo = urllib.parse.urlencode({"client_id": os.environ["GDRIVE_CLIENT_ID"].strip(),
                                    "client_secret": os.environ["GDRIVE_CLIENT_SECRET"].strip(),
                                    "refresh_token": os.environ["GDRIVE_TOKEN"].strip(),
                                    "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=corpo)) as r:
        return json.load(r)["access_token"]


def ok(r):
    if r.status_code >= 300:
        raise SystemExit(f"Erro {r.status_code}: {r.text[:500]}")
    return r.json() if r.text else {}


def conta():
    t = token()
    h = {"Authorization": "Bearer " + t}
    a = ok(requests.get(API + "about", headers=h, params={"fields": "user(emailAddress),storageQuota"}))
    q = a["storageQuota"]
    escopo = requests.get("https://oauth2.googleapis.com/tokeninfo", params={"access_token": t}).json().get("scope")
    print("conta:", a["user"]["emailAddress"])
    print(f"espaço: {int(q['usage']) / 1e9:.2f} GB usados de {int(q.get('limit', 0)) / 1e12:.2f} TB")
    print("escopo:", escopo)


def listar(pasta):
    h = {"Authorization": "Bearer " + token()}
    tok = None
    while True:
        p = {"q": f"'{pasta}' in parents and trashed = false", "fields": "nextPageToken,files(id,name,mimeType,size)",
             "pageSize": 1000, "orderBy": "name", "supportsAllDrives": True, "includeItemsFromAllDrives": True}
        if tok:
            p["pageToken"] = tok
        r = ok(requests.get(API + "files", headers=h, params=p))
        for f in r["files"]:
            tam = "pasta" if f["mimeType"] == PASTA_MIME else f"{int(f.get('size', 0)) / 1e6:.1f} MB"
            print(f"{f['name']}\t{tam}\t{f['id']}")
        tok = r.get("nextPageToken")
        if not tok:
            return


def baixar(fid, saida):
    h = {"Authorization": "Bearer " + token()}
    with requests.get(API + "files/" + fid, headers=h, params={"alt": "media", "supportsAllDrives": True}, stream=True) as r:
        if r.status_code >= 300:
            raise SystemExit(f"Erro {r.status_code}: {r.text[:300]}")
        with open(saida, "wb") as f:
            for c in r.iter_content(8 << 20):
                f.write(c)
    print("baixado", saida)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 1 and a[0] == "conta":
        conta()
    elif len(a) == 2 and a[0] == "listar":
        listar(a[1])
    elif len(a) == 3 and a[0] == "baixar":
        baixar(a[1], a[2])
    else:
        raise SystemExit(__doc__)
