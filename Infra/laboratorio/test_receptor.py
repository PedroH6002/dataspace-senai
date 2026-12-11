import hashlib
import io
import json
import os
import secrets
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import receptor


class Recebimento(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.db = Path(pasta.name) / "entregas.sqlite"
        self.chaves = Path(pasta.name) / "autorizacoes.json"
        self.token = secrets.token_hex(32)
        digest = hashlib.sha256(self.token.encode()).hexdigest()
        self.chaves.write_text(json.dumps({digest: {
            "participante": "provider", "acordo": "teste", "entrega": "lote1",
            "validade": "2099-01-01T00:00:00+00:00",
        }}))
        self.csv = Path(__file__).with_name("telemetria.csv").read_bytes()
        env = patch.dict(os.environ, RECEPTOR_DB=str(self.db), RECEPTOR_AUTORIZACOES=str(self.chaves))
        env.start()
        self.addCleanup(env.stop)

    def enviar(self, corpo, token=None, **campos):
        status = []
        ambiente = {"PATH_INFO": "/receber", "REQUEST_METHOD": "POST",
                    "CONTENT_LENGTH": str(len(corpo)), "CONTENT_TYPE": "text/csv",
                    "HTTP_AUTHORIZATION": "Bearer " + (token or ""),
                    "wsgi.input": io.BytesIO(corpo)}
        ambiente.update(campos)
        list(receptor.receber(ambiente, lambda s, h: status.append(s)))
        return int(status[0].split()[0])

    def test_exige_credencial(self):
        self.assertEqual(self.enviar(self.csv), 401)
        self.assertEqual(self.enviar(self.csv, "desconhecida"), 401)
        self.assertFalse(self.db.exists())

    def test_recusa_token_vencido(self):
        self.chaves.write_text(self.chaves.read_text().replace("2099", "2000"))
        self.assertEqual(self.enviar(self.csv, self.token), 401)

    def test_recusa_valores_invalidos(self):
        corpo = self.csv.replace(b"1507", b"-200", 1)
        self.assertEqual(self.enviar(corpo, self.token), 400)

    def test_metodo_tipo_tamanho_e_campos(self):
        for campos, status in [
                ({"PATH_INFO": "/outra"}, 404), ({"REQUEST_METHOD": "GET"}, 405),
                ({"CONTENT_TYPE": "text/plain"}, 415), ({"CONTENT_LENGTH": "1048577"}, 413),
                ({"CONTENT_LENGTH": "0"}, 400), ({"CONTENT_LENGTH": "9999"}, 400)]:
            with self.subTest(campos=campos):
                self.assertEqual(self.enviar(self.csv, self.token, **campos), status)
        for antigo, novo in [(b"coletado_em", b"outro"), (b"67.8", b"NaN"),
                             (b"RODANDO", b"invalido"), (b"+00:00", b"")]:
            self.assertEqual(self.enviar(self.csv.replace(antigo, novo, 1), self.token), 400)

    def test_entregas_distintas_preservam_as_duas_versoes(self):
        self.assertEqual(self.enviar(self.csv, self.token), 200)
        self.chaves.write_text(self.chaves.read_text().replace("lote1", "lote2"))
        outra = self.csv.replace(b"1507", b"1508", 1)
        self.assertEqual(self.enviar(outra, self.token), 200)
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT corpo FROM entregas ORDER BY entrega").fetchall(),
                             [(self.csv,), (outra,)])

    def test_retry_concorrente_e_conflito_preservam_recibo(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            resultados = list(pool.map(lambda _: self.enviar(self.csv, self.token), range(8)))
        self.assertEqual(resultados, [200] * 8)
        self.assertEqual(self.enviar(self.csv.replace(b"1507", b"1508", 1), self.token), 409)
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT participante, acordo, entrega, corpo FROM entregas").fetchall(),
                             [("provider", "teste", "lote1", self.csv)])


if __name__ == "__main__":
    unittest.main()
