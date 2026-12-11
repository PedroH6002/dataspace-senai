# Laboratório local com dados fictícios

Os modelos em `../consumidores/` criam um conector Sovity CE 16.8.1 e um PostgreSQL por participante. Use os dois arquivos Compose do participante juntos. As três redes de participantes são internas. Uma quarta rede interna conecta somente o roteador e o receptor de B. O Caddy de cada participante publica a UI e a gestão no loopback e atende o DSP em outro listener. O perfil usa HTTP e mock IAM. Para administrar de outra máquina, use encaminhamento SSH até o loopback. Os bloqueadores de uso em rede compartilhada estão na [auditoria](../../docs/auditoria-seguranca-apis.md).

## Preparar o receptor de B

No host Docker Linux, parta da raiz do repositório. O processo do receptor usa UID e GID 65534. Se houver remapeamento de usuários, aplique os IDs correspondentes do host.

```sh
export DIRETORIO_RECIBOS="$PWD/Infra/laboratorio/privado/recibos"
export DIRETORIO_AUTORIZACOES="$PWD/Infra/laboratorio/privado/autorizacoes"
sudo install -d -m 0700 -o 65534 -g 65534 "$DIRETORIO_RECIBOS"
sudo install -d -m 0750 -o root -g 65534 "$DIRETORIO_AUTORIZACOES"
```

Prepare `autorizacoes.json` no segundo diretório. Para subir o receptor sem liberar entregas, use um objeto JSON vazio. O arquivo deve ser legível pelo grupo 65534 e gravável apenas pelo administrador. O exemplo de criação inicial abaixo preserva um arquivo já existente.

```sh
sudo python3 - "$DIRETORIO_AUTORIZACOES/autorizacoes.json" <<'PY'
import os, sys
with open(sys.argv[1], "x") as arquivo:
    os.fchmod(arquivo.fileno(), 0o640)
    os.fchown(arquivo.fileno(), 0, 65534)
    arquivo.write("{}\n")
PY
docker compose -f Infra/laboratorio/compose.yaml up -d --wait
```

## Iniciar um participante

Em `Infra/consumidores`, use `umask 077` e copie `provedor.env.example` para `provedor.env` com permissões 0600. Faça o mesmo com `consumidorb.env.example` e, quando necessário, A. Complete **cada** arquivo com `MANAGEMENT_API_KEY` e `DB_PASSWORD` aleatórios e exclusivos, gerados em um gerenciador de senhas. Defina `ADMIN_PASSWORD_HASH` com o bcrypt da senha de gestão desse participante. O comando interativo abaixo solicita a senha sem passá-la como argumento. Copie o hash para o arquivo .env entre aspas simples, para preservar os cifrões. Mantenha esses arquivos privados.

```sh
docker run --rm -it --network none caddy@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 caddy hash-password
participante() {
  perfil="$1"
  shift
  docker compose --env-file "$perfil.env" -f compose.consumer.yaml -f compose.lab.yaml "$@"
}
participante provedor config --quiet
participante consumidorb config --quiet
participante provedor up -d
participante consumidorb up -d
```

Abra `http://127.0.0.1:11000` para o provedor ou `http://127.0.0.1:22002` para B (A usa 22001). O usuário do laboratório é `operador`. O painel envia um cabeçalho público e Caddy autentica o operador antes de substituí-lo pela chave do conector. Há um perfil administrativo por participante. A delegação por papel requer uma camada adicional.

## Negociar e autorizar uma entrega

1. No provedor, publique uma oferta com GET em `http://fonte:8080/telemetria.csv` e políticas de acesso e contratação para B. Em B, consulte o catálogo do provedor em `http://edc-provedor:8080/api/v1/dsp`, negocie e confira o ID do acordo nos dois conectores.
2. Em B, gere um token aleatório de pelo menos 32 bytes para **uma entrega** e guarde o valor em cofre. Calcule o SHA-256 dos bytes UTF-8 do token sem quebra de linha. O administrador de B inclui uma entrada em `autorizacoes.json` com a forma abaixo. Use o ID real do acordo de teste, um identificador de entrega exclusivo e uma expiração próxima em UTC. Para atualizar o arquivo, prepare outro arquivo no mesmo diretório com as mesmas permissões e faça renomeação atômica. Remover a entrada revoga o token.
3. Na transferência HTTP Push do acordo, use POST em `http://receptor-b:8080/receber`, `Content-Type: text/csv` e `Authorization: Bearer <token>`. Configure a credencial no destino aprovado e proteja seu acesso. O EDC pode guardar propriedades do destino com o processo. Use um token curto e revogável, distinto da chave administrativa. Cabeçalhos sensíveis não devem aparecer em capturas, logs ou histórico de shell. Registre o ID de processo atribuído pelo EDC junto ao ID de entrega no controle do operador.

```json
{
  "<sha256-do-token>": {
    "participante": "provider",
    "acordo": "<id-do-acordo>",
    "entrega": "<id-da-entrega>",
    "validade": "<data-hora-ISO-8601-com-fuso>"
  }
}
```

Um 200 confirma o commit SQLite. O mesmo conteúdo para a mesma chave participante/acordo/entrega recebe 200 novamente. Divergência recebe 409. Outra entrega autorizada recebe outra linha. O recibo contém os bytes exatos, SHA-256 e horário UTC. O vínculo é provisionado pelo administrador. A aplicação não consulta o estado do acordo no EDC nem atesta o processo remoto. O token atravessa a rede interna em HTTP.

## Conferir e encerrar

```sh
python3 -B -m unittest discover -s Infra/laboratorio -p test_receptor.py
```

No SQLite em `$DIRETORIO_RECIBOS/telemetria.sqlite`, consulte `SELECT participante, acordo, entrega, recebido_em, sha256, length(corpo) FROM entregas` com acesso administrativo de leitura e compare o hash da fonte local. Antes de uma migração do receptor legado, preserve o último CSV em separado e registre sua origem. O banco novo não reconstrói versões já sobrescritas.

Encerre primeiro os participantes com `participante consumidorb down` e `participante provedor down` na pasta dos modelos. Depois, na raiz, use `docker compose -f Infra/laboratorio/compose.yaml down`. O banco de recibos permanece no host e os volumes do EDC permanecem por projeto. Defina prazo de retenção, backup, restauração e expurgo conforme a finalidade dos dados.
