"""Recebe lotes de telemetria fictícia previamente autorizados pelo consumidor."""

import csv
import hashlib
import io
import json
import math
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from wsgiref.simple_server import make_server

CABECALHO = ["coletado_em", "temperatura", "rpm", "status"]
LIMITE = 1024 * 1024


def autorizacao(cabecalho):
    esquema, _, token = cabecalho.partition(" ")
    if esquema.lower() != "bearer" or not token or not token.isascii():
        return None
    digest = hashlib.sha256(token.encode("ascii")).hexdigest()
    arquivo = Path(os.environ["RECEPTOR_AUTORIZACOES"])
    permissao = json.loads(arquivo.read_text()).get(digest)
    if permissao and datetime.fromisoformat(permissao["validade"]) > datetime.now(timezone.utc):
        return permissao
    return None


def validar_csv(corpo):
    linhas = csv.reader(io.StringIO(corpo.decode("utf-8"), newline=""), strict=True)
    if next(linhas, None) != CABECALHO:
        raise ValueError
    quantidade = 0
    for data, temperatura, rpm, status in linhas:
        if datetime.fromisoformat(data).tzinfo is None or not math.isfinite(float(temperatura)):
            raise ValueError
        if int(rpm) < 0 or status not in {"RODANDO", "ALARME"}:
            raise ValueError
        quantidade += 1
    if not quantidade:
        raise ValueError


def registrar(permissao, corpo):
    chave = tuple(permissao[campo] for campo in ("participante", "acordo", "entrega"))
    digest = hashlib.sha256(corpo).hexdigest()
    with closing(sqlite3.connect(os.environ["RECEPTOR_DB"])) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS entregas (
            participante TEXT NOT NULL, acordo TEXT NOT NULL, entrega TEXT NOT NULL,
            recebido_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            sha256 TEXT NOT NULL, corpo BLOB NOT NULL,
            PRIMARY KEY (participante, acordo, entrega))""")
        db.execute("""INSERT INTO entregas (participante, acordo, entrega, sha256, corpo)
                      VALUES (?, ?, ?, ?, ?) ON CONFLICT (participante, acordo, entrega)
                      DO NOTHING""", (*chave, digest, corpo))
        anterior, = db.execute("""SELECT sha256 FROM entregas
            WHERE participante=? AND acordo=? AND entrega=?""", chave).fetchone()
        return digest == anterior


def receber(ambiente, responder):
    def resposta(status, cabecalhos=()):
        responder(status, [("Content-Length", "0"), *cabecalhos])
        return []

    if ambiente["PATH_INFO"] != "/receber":
        return resposta("404 Not Found")
    if ambiente["REQUEST_METHOD"] != "POST":
        return resposta("405 Method Not Allowed", [("Allow", "POST")])
    permissao = autorizacao(ambiente.get("HTTP_AUTHORIZATION", ""))
    if not permissao:
        return resposta("401 Unauthorized", [("WWW-Authenticate", "Bearer")])
    if ambiente.get("CONTENT_TYPE", "").partition(";")[0].strip().lower() != "text/csv":
        return resposta("415 Unsupported Media Type")
    try:
        tamanho = int(ambiente.get("CONTENT_LENGTH") or 0)
        if tamanho > LIMITE:
            return resposta("413 Payload Too Large")
        if tamanho <= 0:
            raise ValueError
        corpo = ambiente["wsgi.input"].read(tamanho)
        if len(corpo) != tamanho:
            raise ValueError
        validar_csv(corpo)
    except (ValueError, csv.Error):
        return resposta("400 Bad Request")
    if not registrar(permissao, corpo):
        return resposta("409 Conflict")
    return resposta("200 OK")


if __name__ == "__main__":
    with make_server("0.0.0.0", 8081, receber) as servidor:
        servidor.serve_forever()
