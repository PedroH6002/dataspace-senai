# Subir Consumidor A e Consumidor B — Dataspace SENAI

> Guia histórico das VMs. Para o perfil de laboratório com gestão autenticada e recibos persistentes, use [o roteiro atual](laboratorio/README.md).

Guia para o desenvolvedor responsável pela instalação. Preparado em **25/11/2026** para a demonstração Sovity EDC CE **16.8.1** que já funciona no DS-CORE.

## 1. Objetivo e resultado esperado

| Máquina | IP | Papel | Interface HTTP | ID do participante EDC |
| --- | --- | --- | --- | --- |
| DS-CORE / Provedor | 10.189.87.232 | Provedor existente | http://10.189.87.232:11000/ | `provider` |
| DS-PARTNER / Consumidor A | 10.189.87.233 | Empresa A | http://10.189.87.233:22000/ | `consumer-a` |
| DS-MONITOR / Consumidor B | 10.189.87.234 | Empresa B | http://10.189.87.234:22000/ | `consumer-b` |

A porta 22000 pode ser usada nas duas máquinas porque os IPs são diferentes.

Cada consumidor terá quatro containers próprios: Caddy, frontend, conector Java e PostgreSQL. Cada máquina terá seu próprio volume de banco.

**Estado anterior confirmado:** os oito containers da demo estavam no DS-CORE. O SSH do Consumidor A funcionou, mas o Docker estava ausente. A instalação dos consumidores deste pacote ainda precisa ser executada e validada na rede da escola.

Este pacote cria consumidores novos, com bancos novos. Não migra contratos, ativos, políticas ou segredos do consumidor antigo do DS-CORE. Se esses dados precisarem ser mantidos, faça uma migração específica antes de aposentar a instância antiga.

O pacote utiliza as imagens oficiais já conhecidas, com PostgreSQL 17 e interface original em inglês. A tradução, as logos e a identificação visual no canto superior esquerdo serão entregues em outra alteração. Os títulos configurados aqui identificam os conectores no painel e não substituem essa personalização visual.

## 2. Arquivos do pacote

| Arquivo | Uso |
| --- | --- |
| `compose.consumer.yaml` | Quatro serviços para um consumidor |
| `Caddyfile` | Recebe HTTP por IP e encaminha UI e APIs |
| `consumidora.env.example` | Modelo específico da Empresa A |
| `consumidorb.env.example` | Modelo específico da Empresa B |
| `preparar.sh` | Cria `.env` com segredos aleatórios, sem sobrescrever um existente |
| `compose.provider-lan.yaml` | Ajusta os endereços anunciados pelo provedor existente |

A mesma configuração é usada em A e B; o `.env` determina IP, nome e identidade. Não copie o `.env` gerado de A para B.

## 3. Acesso SSH a cada máquina

No PowerShell **x86** utilizado nos testes:

```powershell
& "$env:WINDIR\Sysnative\OpenSSH\ssh.exe" root@10.189.87.233
```

Para B:

```powershell
& "$env:WINDIR\Sysnative\OpenSSH\ssh.exe" root@10.189.87.234
```

Para o provedor:

```powershell
& "$env:WINDIR\Sysnative\OpenSSH\ssh.exe" root@10.189.87.232
```

No PowerShell de 64 bits, use `ssh` ou substitua `Sysnative` por `System32`. Digite a senha fornecida pela TI. Ela fica invisível durante a digitação. Confirme a identificação da chave do servidor no primeiro acesso.

Os comandos Linux seguintes são executados **depois do login SSH**, no servidor correspondente. Use `hostname` e `hostname -I` para conferir a máquina.

## 4. Preparar cada consumidor: sistema, rede e Docker

Confira:

```bash
hostname
hostname -I
cat /etc/os-release
uname -m
```

Os comandos de instalação abaixo foram preparados para **Ubuntu 24.04 / x86_64**. Se B usar outro sistema, adapte a instalação pela documentação oficial antes de seguir.

Teste o acesso ao provedor, em A e depois em B:

```bash
ping -c 4 10.189.87.232
```

```bash
curl -I --max-time 10 http://10.189.87.232:11000/
```

ICMP pode estar filtrado: ping falhar e HTTP responder não significa ausência de comunicação. O conector precisa de TCP/HTTP.

Confira o Docker antes de instalar:

```bash
docker version
docker compose version
```

Se ele já responder com cliente e servidor, prossiga para o envio dos arquivos. Caso retorne `docker: command not found`, instale como root, um bloco por vez:

```bash
apt update
apt install -y ca-certificates curl openssl
```

```bash
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
```

Copie o bloco inteiro, incluindo `EOF_APT`:

```bash
cat > /etc/apt/sources.list.d/docker.sources <<'EOF_APT'
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: noble
Components: stable
Architectures: amd64
Signed-By: /etc/apt/keyrings/docker.asc
EOF_APT
```

```bash
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker
```

Verifique:

```bash
docker version
docker compose version
docker run --rm hello-world
```

O esperado é cliente e servidor em `docker version`, versão do Compose e `Hello from Docker!` no último teste. Se houver erro, registre-o antes de continuar. Os ambientes são containers Linux: falhas de permissão, cgroups ou runtime podem depender da configuração que a TI liberou no host.

## 5. Enviar os arquivos do Windows para os consumidores

Extraia o ZIP. Abra o PowerShell na pasta que contém o diretório `Consumidores-Dataspace-SENAI`.

Envie a pasta para A:

```powershell
& "$env:WINDIR\Sysnative\OpenSSH\scp.exe" -r .\Consumidores-Dataspace-SENAI root@10.189.87.233:/root/
```

Envie a mesma pasta original para B:

```powershell
& "$env:WINDIR\Sysnative\OpenSSH\scp.exe" -r .\Consumidores-Dataspace-SENAI root@10.189.87.234:/root/
```

Use `System32` no lugar de `Sysnative` se o PowerShell for de 64 bits. Esses comandos são executados **no Windows**, não dentro do SSH do Linux.

Alternativamente, a TI pode colocar essa pasta nos servidores por outro método de transferência. O caminho esperado pelos próximos comandos é `/root/Consumidores-Dataspace-SENAI`.

## 6. Subir a Empresa A

Entre por SSH em **10.189.87.233** e execute:

```bash
cd /root/Consumidores-Dataspace-SENAI
bash preparar.sh a
```

Confira somente os campos de identificação:

```bash
grep -E '^(COMPOSE_PROJECT_NAME|HTTP_PORT|PUBLIC_HOST|PARTICIPANT_ID|PARTICIPANT_NAME)=' .env
```

O resultado deve conter:

```text
COMPOSE_PROJECT_NAME=dataspace-consumidor-a
HTTP_PORT=22000
PUBLIC_HOST=10.189.87.233:22000
PARTICIPANT_ID=consumer-a
PARTICIPANT_NAME="Consumidor A - Empresa A"
```

O script também cria `MANAGEMENT_API_KEY` e `DB_PASSWORD` aleatórios. A mesma chave de gerenciamento é aplicada ao front e ao backend deste participante. Guarde o `.env` no servidor, fora do Git. Se ele já existir, o script o preserva: confira se pertence mesmo a A.

Valide, baixe as imagens e inicie, aguardando sucesso em cada comando:

```bash
docker compose --env-file .env -f compose.consumer.yaml config --quiet
```

```bash
docker compose --env-file .env -f compose.consumer.yaml pull
```

```bash
docker compose --env-file .env -f compose.consumer.yaml up -d
```

Confira:

```bash
docker compose --env-file .env -f compose.consumer.yaml ps
```

O banco deve passar no healthcheck. O conector pode levar algum tempo para inicializar o banco e suas APIs. Consulte os logs se a interface responder com erro durante a inicialização:

```bash
docker compose --env-file .env -f compose.consumer.yaml logs --tail 80 consumer consumer-ui consumer-connector consumer-connector-db
```

No navegador, abra **http://10.189.87.233:22000/**.

## 7. Subir a Empresa B

Entre por SSH em **10.189.87.234**. Execute os mesmos procedimentos, mudando o perfil para **b**:

```bash
cd /root/Consumidores-Dataspace-SENAI
bash preparar.sh b
```

Confira:

```bash
grep -E '^(COMPOSE_PROJECT_NAME|HTTP_PORT|PUBLIC_HOST|PARTICIPANT_ID|PARTICIPANT_NAME)=' .env
```

Valores esperados:

```text
COMPOSE_PROJECT_NAME=dataspace-consumidor-b
HTTP_PORT=22000
PUBLIC_HOST=10.189.87.234:22000
PARTICIPANT_ID=consumer-b
PARTICIPANT_NAME="Consumidor B - Empresa B"
```

Valide e suba:

```bash
docker compose --env-file .env -f compose.consumer.yaml config --quiet
```

```bash
docker compose --env-file .env -f compose.consumer.yaml pull
```

```bash
docker compose --env-file .env -f compose.consumer.yaml up -d
```

```bash
docker compose --env-file .env -f compose.consumer.yaml ps
```

Abra **http://10.189.87.234:22000/**. O painel deve identificar o conector como Consumidor B - Empresa B.

Se B será instalado depois, conclua A primeiro e retome esta seção quando o terceiro servidor estiver disponível.

## 8. Ajustar o provedor existente para a rede real

Este passo é necessário: a demo ainda anunciava endereços como `http://provider/api/v1/dsp`, acessíveis somente pela rede Docker local. Agora o endereço anunciado deve incluir o IP do DS-CORE e a porta 11000, permitindo callbacks e transferências entre máquinas.

No **Windows**, envie o arquivo de override à pasta da demo do DS-CORE:

```powershell
& "$env:WINDIR\Sysnative\OpenSSH\scp.exe" .\Consumidores-Dataspace-SENAI\compose.provider-lan.yaml root@10.189.87.232:/root/DataSpace/edc-ce-DataSpace-main/docs/deployment-guide/goals/local-demo-ce/
```

Entre por SSH em **10.189.87.232**:

```bash
cd /root/DataSpace/edc-ce-DataSpace-main/docs/deployment-guide/goals/local-demo-ce
```

O projeto existente foi confirmado como `local-demo-ce`. Utilize explicitamente esse nome para aplicar a alteração sobre o provedor e seu banco existentes:

```bash
docker compose -p local-demo-ce -f docker-compose.yaml -f compose.provider-lan.yaml config --quiet
```

```bash
docker compose -p local-demo-ce -f docker-compose.yaml -f compose.provider-lan.yaml up -d provider-connector
```

Confira:

```bash
docker compose -p local-demo-ce -f docker-compose.yaml -f compose.provider-lan.yaml ps
```

No painel do provedor em **http://10.189.87.232:11000/**, o endereço DSP anunciado deve ser:

```text
http://10.189.87.232:11000/api/v1/dsp?participantId=provider
```

A lista de catálogos pré-configurados apontará para A e B. Se B ainda não estiver instalado, teste apenas A.

Nas operações futuras do provedor, continue passando os dois arquivos `-f`. Um `up` feito somente com o Compose original pode restaurar os valores antigos de ambiente.

## 9. Testar comunicação entre servidores e containers

### Do provedor para cada consumidor

No DS-CORE:

```bash
curl -I --max-time 10 http://10.189.87.233:22000/
```

```bash
curl -I --max-time 10 http://10.189.87.234:22000/
```

### Dos consumidores para o provedor

Em A e depois em B:

```bash
curl -I --max-time 10 http://10.189.87.232:11000/
```

### A partir da rede Docker de cada conector

Ainda na pasta do pacote em cada consumidor, teste o acesso usando um container temporário na mesma rede do conector. Isso verifica também o caminho que depende da rede Docker/NAT:

```bash
connector_id=$(docker compose --env-file .env -f compose.consumer.yaml ps -q consumer-connector)
```

```bash
network_name=$(docker inspect --format '{{range $name, $config := .NetworkSettings.Networks}}{{$name}}{{end}}' "$connector_id")
```

```bash
docker run --rm --network "$network_name" curlimages/curl:8.12.1 -I --max-time 10 http://10.189.87.232:11000/
```

Esse teste baixa uma imagem auxiliar de curl. Se o registro estiver inacessível, isso não comprova uma falha de comunicação com o provedor; resolva o download ou carregue a imagem previamente.

Para testar a direção inversa na rede do conector do provedor, obtenha seu ID no DS-CORE:

```bash
connector_id=$(docker compose -p local-demo-ce -f docker-compose.yaml -f compose.provider-lan.yaml ps -q provider-connector)
```

```bash
network_name=$(docker inspect --format '{{range $name, $config := .NetworkSettings.Networks}}{{$name}}{{end}}' "$connector_id")
```

```bash
docker run --rm --network "$network_name" curlimages/curl:8.12.1 -I --max-time 10 http://10.189.87.233:22000/
```

Repita para `10.189.87.234` quando B estiver ativo.

### Teste funcional EDC pela interface

Em cada consumidor:

1. Abra sua interface pela URL da tabela inicial.
2. Entre em **Catalog Browser**.
3. Selecione o provedor pré-configurado. Se precisar preencher manualmente, use o endereço completo abaixo.
4. Consulte o catálogo e registre o resultado ou erro retornado.

```text
http://10.189.87.232:11000/api/v1/dsp?participantId=provider
```

Um catálogo vazio pode ser um resultado correto se o provedor ainda não publicou ofertas. Um erro de conexão/autenticação/protocolo exige análise dos logs. Fazer `GET` diretamente em `/api/v1/dsp` não substitui a consulta DSP e pode retornar erro de método.

A conclusão desta etapa deve ser registrada como consulta ao catálogo remoto. A negociação de contrato e a transferência do arquivo JSON são testes posteriores, que dependem de publicar um ativo, políticas e uma oferta no provedor.

## 10. Aposentar o consumidor antigo do DS-CORE

Execute somente depois de validar A e, quando aplicável, B. Esse passo encerra a instância antiga na porta 22000 do DS-CORE:

```bash
cd /root/DataSpace/edc-ce-DataSpace-main/docs/deployment-guide/goals/local-demo-ce
```

```bash
docker compose -p local-demo-ce -f docker-compose.yaml -f compose.provider-lan.yaml stop consumer consumer-ui consumer-connector consumer-connector-db
```

O volume do banco antigo permanece preservado para eventual recuperação. Para manter apenas o provedor nas próximas inicializações, informe os serviços explicitamente:

```bash
docker compose -p local-demo-ce -f docker-compose.yaml -f compose.provider-lan.yaml up -d provider provider-ui provider-connector provider-connector-db
```

Um `up -d` sem seleção de serviços também iniciaria o consumidor antigo definido no Compose original.

## 11. Problemas conhecidos

| Sintoma | Verificação / ação |
| --- | --- |
| SSH não reconhecido no PowerShell x86 | Use o caminho `Sysnative` informado na seção 3 |
| Docker ausente | Execute a instalação e valide com `hello-world` |
| Falha de download / `unauthorized` no GHCR | Verifique saída para o registro e a autorização da imagem. Quando exigido pela organização, autentique com `docker login ghcr.io` usando credenciais próprias. Outra opção é transferir imagens com `docker save` e `docker load` |
| Porta 22000 já em uso | Confira `docker ps` e `ss -lntp`; identifique o processo antes de trocar ou encerrar algo |
| Interface em branco por IP | Confira que o Caddyfile começa com `:80 {`, exatamente nessa ordem |
| Redireciona para HTTPS ou remove a porta | Confirme o Caddyfile efetivamente carregado e teste em janela anônima, usando `http://` e a porta completa |
| Caddy retorna 502 | Confira `consumer-ui`, `consumer-connector` e seus logs; podem estar inicializando ou falhando |
| API retorna erro de autenticação | Confira se UI e conector recebem a mesma chave do `.env` |
| Front abre, mas consulta ao catálogo falha | Confira os IPs anunciados, o ID `provider`, o caminho DSP e o alcance a partir da rede Docker |
| Alterou `DB_PASSWORD` depois de criar o banco | O PostgreSQL não troca a senha de um banco existente apenas alterando essa variável. Preserve o `.env` original ou faça uma alteração de senha administrada |

Para recarregar um Caddyfile editado nos consumidores:

```bash
docker compose --env-file .env -f compose.consumer.yaml up -d --no-deps --force-recreate consumer
```

Para atualizar variáveis de ambiente, use `up -d` nos serviços afetados. `restart` sozinho não incorpora alterações de ambiente feitas no Compose.

## 12. Editar localmente e aplicar depois

Sim: mantenha os arquivos de configuração e o código no computador do desenvolvedor, revise as alterações e versione-os no Git. Envie os arquivos revisados ao servidor por SCP. O `.env` com as credenciais reais permanece em cada servidor.

Este pacote usa imagens oficiais existentes: editar YAML/Caddyfile não exige compilar o backend ou o frontend. Para alterações de código do front, o fluxo será editar localmente, testar, construir uma imagem personalizada com tag de versão e distribuí-la aos servidores por registro ou `docker save`/`docker load`. Essa nova imagem é uma etapa separada da instalação descrita aqui.

O perfil do participante deve ser configurado corretamente em cada máquina. Bancos e identidades independentes são necessários mesmo quando as máquinas usam a mesma imagem.

## 13. Evidências para a documentação

Registre para A e para B:

- IP e hostname reais.
- Resultado de `docker version` e `docker compose version`.
- Resultado de `hello-world`.
- Quatro serviços em execução e banco saudável.
- Interface aberta no IP correto, com o título do participante correspondente.
- Endereço DSP anunciado usando IP e porta reais.
- Resposta HTTP entre máquinas e a partir das redes Docker.
- Resultado da consulta ao catálogo do provedor.
- Data, responsável e mensagens de erro encontradas.

Critério de entrega: A e B funcionam em suas próprias máquinas, consultam o catálogo do provedor por rede e anunciam seus próprios endereços para retorno. Ping e abertura do front isoladamente não comprovam uma transferência EDC completa.

## 14. Escopo do piloto e referências

A configuração utiliza **HTTP**, `sovity-mock-iam`, PostgreSQL 17 e imagens Sovity 16.8.1, acompanhando a demonstração existente. Uma integração produtiva exige um trabalho próprio de identidade e TLS. A adaptação solicitada anteriormente para MySQL não está incluída neste procedimento.

- [Compose de referência da demonstração Sovity](https://github.com/sovity/edc-ce/blob/main/docs/deployment-guide/goals/local-demo-ce/docker-compose.yaml)
- [Configuração dos conectores e endpoints](https://github.com/sovity/edc-ce/blob/main/docs/deployment-guide/config/connector-ce/README.md)
- [Control plane com data plane integrado](https://github.com/sovity/edc-ce/blob/main/docs/deployment-guide/goals/production-ce/cp-with-integrated-dp.md)
- [Instalação oficial Docker no Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Caddy: endereços e correspondência de host](https://caddyserver.com/docs/caddyfile/concepts#addresses)
- [Docker Compose: iniciar e recriar serviços](https://docs.docker.com/reference/cli/docker/compose/up/)

Validação do pacote: sintaxe YAML, scripts e configuração Caddy verificados localmente. Os comandos Docker Compose não foram executados contra um daemon local. A execução nas máquinas da escola e a consulta de catálogo precisam ser comprovadas pelo responsável pela implantação.
