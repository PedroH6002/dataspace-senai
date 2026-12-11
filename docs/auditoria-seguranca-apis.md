# Auditoria defensiva das APIs do Dataspace SENAI

## Bloqueadores para uso com dados reais

**O perfil versionado nesta revisão é para laboratório.** Os pares ainda usam mock IAM e HTTP, inclusive para o token do Push. Antes de usar dados reais, exigir identidade verificável, transporte autenticado e cifrado e teste negativo de autorização por ativo, acordo e processo. O cadastro de destino e a política de saída precisam vincular cada par aos serviços permitidos. A gestão tem um único papel administrativo. Ainda faltam homologação das imagens do conector e UI, retenção operacional dos recibos e inspeção dos listeners, filtros e credenciais das VMs.

**O ZIP histórico mantém a gestão no mesmo listener que os pares e distribui a chave do conector à UI.** O perfil novo fica em `Infra/consumidores/` e `Infra/laboratorio/`. Publicar este commit não atualiza uma VM nem altera a cópia irmã. Migrar o perfil e rotacionar credenciais já distribuídas são ações distintas.

## Vulnerabilidades tratadas no código da branch

| Achado | Mudança que entra na branch | Verificação e risco residual |
|---|---|---|
| 01 · Chave administrativa no navegador e gestão no listener dos pares | Caddy verifica a senha do operador, remove esse cabeçalho antes do upstream e injeta a chave real do lado servidor. A UI recebe só um marcador público. O listener de pares só encaminha DSP/public/proxy. Ver `Infra/consumidores/Caddyfile:2–35` e `Infra/consumidores/compose.consumer.yaml:5–22` | Painel anônimo 401, gestão autenticada sem cabeçalho personalizado 403 e dashboard autenticado 200. A chave gerada para o ensaio estava ausente no HTML do painel. O roteador do par retornou 404 para gestão. Falta autorização individual por função |
| 02 · Entrega sem credencial | O receptor verifica o hash do bearer e a validade de uma autorização local antes de ler o CSV. O cadastro associa participante, acordo e lote. O arquivo de autorizações é montado somente para leitura. Ver `Infra/laboratorio/receptor.py:19–28,68–79` e `Infra/laboratorio/compose.yaml:40–57` | Ausência, token desconhecido e token vencido recusados. O titular do bearer pode agir até revogação/expiração. A identidade do canal e a sincronização da autorização com o estado EDC ficam pendentes |
| 05 · Sobrescrita e ausência de recibo | SQLite grava conteúdo e recibo na mesma transação, com unicidade de participante/acordo/entrega e hash. O diretório persiste no host. Ver `Infra/laboratorio/receptor.py:46–60`, `Infra/laboratorio/compose.yaml:47–56` | Oito retries concorrentes idênticos geraram um recibo. Conteúdo divergente para o mesmo lote retornou 409 e preservou os bytes anteriores. Dois lotes distintos conservaram as duas versões. Backup, expurgo e vínculo ao ID final do processo continuam operacionais |
| 06 · Conector com saída ampla | O perfil de laboratório cria uma rede Docker interna por participante e outra exclusiva para o roteador e o receptor. Apenas o Caddy de cada participante também se conecta à rede administrativa. Ver `Infra/laboratorio/compose.yaml:60–66`, `Infra/consumidores/compose.lab.yaml:3–13` | Mitigação de alcance. Serviços internos ainda acessíveis precisam de allowlist por participante e recurso. Roteamento de host ou overrides nas VMs pedem inspeção |
| 07 · CSV aceita campos inválidos e a borda não limita frequência | Validação de tipo de mídia, teto de 1 MiB, UTF-8, colunas, fuso do timestamp, temperatura finita, RPM não negativo e estados do simulador. O proxy limita corpo, taxa e conexões por IP. Ver `Infra/laboratorio/receptor.py:31–43,75–88` e `Infra/laboratorio/rotas.conf:4–5,31–43` | Testes de formato e fronteiras, rejeição antes da gravação e aceite em blocos. O receptor só se conecta à rede do roteador. Limites de engenharia por máquina e quota por identidade continuam pendentes |
| 08 · Imagens móveis e credenciais de exemplo | O Compose novo exige segredos por participante. Os modelos contêm só identificação e rede. Todas as imagens de runtime do laboratório estão fixadas por digest. Caddy passou para 2.11.9. Ver `Infra/consumidores/compose.consumer.yaml:3–22,24–37,53–58`, `Infra/laboratorio/compose.yaml:2–3,32–35` | Base e imagens examinadas localmente. Os avisos remanescentes estão na triagem abaixo. O ZIP permanece disponível como histórico |
| 09 · OPC UA exposto no host sem identidade de cliente configurada | O Compose do simulador publica 4840 em 127.0.0.1. O servidor continua ouvindo dentro de sua rede Docker. Evidências em `infra_OPCUA/docker-compose.simulador.yml:5–6` e `infra_OPCUA/simulador/maquina-sim.py:7–19` | Antes, a publicação sem IP permitia leitura da telemetria simulada pelas interfaces alcançáveis. Antes da correção, baixa no laboratório e alta condicional com telemetria real em rede compartilhada. A leitura local foi preservada. Para uso industrial, homologar certificados, política OPC UA e ACL da rede |
| 10 · Simulador executava como root, incluía o contexto inteiro e instalava dependência sem versão | Build em dois estágios, cópia somente dos dois programas, UID/GID 65534, versão direta de asyncua 2.2.0 e runtime sem pip instalado. Ver `infra_OPCUA/simulador/Dockerfile:1–13` e `infra_OPCUA/simulador/.dockerignore:1–4` | Antes, a seleção do pacote variava por build e um arquivo local podia entrar na imagem. Impacto baixo no ensaio e médio na rede compartilhada. Build final testado com cinco leituras e nova varredura. Transitivos ainda dependem do índice de build |

### Outras superfícies do projeto

- **Instalador e administração privilegiada.** `infra_OPCUA/get-docker.sh:109,122–130,474–479,601–612` obtém a chave do repositório e executa operações privilegiadas. A comparação com a revisão upstream indicada diferiu apenas na atribuição do SHA na linha 109 após normalizar as quebras de linha. O guia usa HTTPS e APT com Signed-By, mas instrui login SSH direto como root com senha fornecida pela TI (`Infra/README.md:41–58,100–115`). Comprometimento dessa credencial daria controle do host, dos volumes e das credenciais das APIs. Baixa no laboratório, alta se SSH com senha estiver habilitado em rede compartilhada. Inspecionar métodos efetivos no sshd e firewall, adotar contas nominativas, chaves e elevação auditada. Conferir a âncora de confiança com a TI. O instalador foi lido e validado sintaticamente, sem instalação no host. [Revisão do instalador Docker](https://github.com/docker/docker-install/blob/8ad27bd3ac871feabe62f1d926c4067800c1732f/install.sh)
- **Credenciais, documentação e capturas.** Gitleaks 8.30.1 examinou o diretório, o conteúdo arquivado e o histórico alcançável de HEAD. Na varredura inicial da árvore, zero alertas. O alerta histórico em `fa6b6d060d:infra/docker-compose.yaml:186` correspondia à URL JDBC sem senha ou token. Nas quatro capturas distintas (oito arquivos), a triagem de texto por OCR encontrou telas operacionais. OCR e detectores por padrão não garantem ausência de segredo. O gerador do ZIP usa OpenSSL, `umask 077` e preserva .env existente (`Z/preparar.sh:9–17`). Manter rotação e revisão de anexos antes de publicação.
- **Demais diretórios.** `connector/` e `data/` contêm marcadores Git. A lógica Java e a UI vêm de imagens de terceiros. O código próprio do simulador fornece dados aleatórios e o cliente de teste apenas os lê (`infra_OPCUA/simulador/maquina-sim.py:23–31`, `infra_OPCUA/simulador/teste_cliente.py:6–12`). Não há backend industrial próprio versionado para auditar no lugar do binário EDC.

## Escopo e procedência

As tabelas de inventário e os achados 01–08 abaixo documentam a base anterior às correções. As evidências da nova implementação usam os caminhos sem prefixo na tabela de mudanças acima.

Revisão local de 10/12/2026. Checkout de entrega na branch `vinícios`, HEAD `805b819e620866b53a4d63cedf9781f2a508cf3d`. O arquivo `docs/progresso-10-12-2026/README.md` já tinha edição local. Neste checkout estão o ZIP histórico e o relato do aceite. Os fontes do laboratório usados naquele aceite estão na pasta irmã. Uma reprodução a partir de um clone apenas deste HEAD precisa desses arquivos adicionais.

| Referência usada abaixo | Origem da evidência |
|---|---|
| Caminho sem prefixo | Árvore de trabalho de `vinícios` |
| `Z/` | Membro de `Infra/Consumidores-Dataspace-SENAI.zip`, sob `Consumidores-Dataspace-SENAI/`. Linhas contadas dentro do membro |
| `C/`, `L/` | Respectivamente `../dataspace-senai-main/Infra/consumidores/` e `../dataspace-senai-main/Infra/laboratorio/`. Cópia local sem Git, de origem documentada em `main` no SHA `ee2cd894f8ceb74f3ba610d4ef71bfab431f120b`. Esse SHA identifica a base, não autentica as alterações da cópia. Ver `../dataspace-senai-main/docs/alteracoes-onboarding.md:7` |
| Imagem | Inspeção local do cliente JavaScript da UI e das classes empacotadas em `/app/app.jar`. Digests ao final. Presença de uma operação no binário indica implementação candidata. O registro dos módulos e as permissões em cada VM precisam de confirmação |
| Histórico | `docs/progresso-10-12-2026/README.md:12–19` e `../dataspace-senai-main/docs/alteracoes-onboarding.md:82–88`. Teste anterior com dados fictícios |

Para identificar a revisão sem Git, o SHA-256 de `C/compose.consumer.yaml` é `135e97d7891498a613a84a28b749a6cec729f054784d69f0a6b7a29e70ae28b0` e o de `L/receptor.py` é `b554df1e1412abd2b369acbfea52a1c8996d132986acf1a2b5daa6568db0f3c2`.

A severidade considera dois cenários. No **laboratório**, o operador controla o host, os serviços usam dados fictícios e cada participante tem sua rede Docker. Na **rede compartilhada**, outros usuários ou cargas podem alcançar os serviços indicados e os dados têm valor operacional. Alta significa risco material à gestão, confidencialidade ou integridade do participante. Média indica efeito localizado ou dependente de permissões e conectividade adicionais. Baixa indica alcance limitado no ensaio. Não se pressupõem privilégio root, controle do Docker, exposição à internet ou comprometimento de VM.

O mapeamento API1–API10 segue a edição 2023. As categorias indicam qual controle foi examinado. Uma lacuna de evidência não comprova falha do produto. [OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)

## Fronteiras de confiança e inventário da configuração anterior

| Entrada no laboratório | Rede e controle de entrada |
|---|---|
| **G — gestão** | Navegador do operador → Caddy em loopback (provedor 11000, A 22001, B 22002) → UI 8080 ou conector 11002. Caddy e portas internas também são alcançáveis pelos serviços da rede Docker do próprio participante. O Nginx entre participantes devolve 404 para gestão. Ver `C/compose.consumer.yaml:5–20`, `C/compose.lab.yaml:3–11`, `C/Caddyfile:1–9`, `L/README.md:28`, `L/rotas.conf:17–25` |
| **D — DSP e data plane** | Redes provider, consumer-a e consumer-b → Nginx em 8080 → Caddy do participante de destino em 80 → conector em 11003, 11005 ou 11006. Os mesmos prefixos passam pelo Caddy local. O roteador escolhe o participante pelo host e filtra prefixos. Não verifica a identidade do par. Ver `L/compose.yaml:13–21`, `L/rotas.conf:4–25`, `C/Caddyfile:3–9` |
| **R — entrega e fonte** | O data plane do provedor lê o CSV da fonte em sua própria rede. O nome receptor-b é anunciado nessa rede e o Nginx compartilha as três redes. O vhost seleciona por Host, sem ACL por rede de origem. O receptor também escuta diretamente na rede de B em 8081. Fonte e receptor sem publicação de porta no host. Ver `L/compose.yaml:13–43`, `L/rotas.conf:27–39`, `L/receptor.py:42–44` |
| **Persistência** | Conector → PostgreSQL próprio com senha e volume por projeto. Sem porta de banco publicada no Compose examinado. O receptor grava em seu próprio sistema de arquivos. Ver `C/compose.consumer.yaml:24–35,50–66`, `L/compose.yaml:32–43` |

Na tabela, cada linha herda as redes da entrada indicada. Os caminhos de gestão são relativos a **G = `/api/management`**, os de protocolo a **D = `/api/v1/dsp`**. O roteamento dos prefixos está em `C/Caddyfile:2–9` e `Z/Caddyfile:2–9`. As famílias v3 abaixo foram identificadas nos controladores de gestão e os sufixos de protocolo nos controladores DSP do JAR 16.8.1. O fluxo funcional está descrito em `L/README.md:43–49`.

| Entrada e rota | Operação e ator previsto | Autenticação atual e ponto de autorização |
|---|---|---|
| G · `/v3/assets`, `/v3/policydefinitions`, `/v3/contractdefinitions` (coleção, consulta `/request` e objeto por ID) | Curador do participante publica ou altera ativo, políticas e associação à oferta | Chave local no middleware de gestão. Confirmar separação entre leitura, escrita e publicação e filtragem de campos sensíveis no serviço. A política da oferta regula a relação com o par |
| G · `/v3/catalog/request` | Operador autorizado do consumidor pede ao seu conector o catálogo de um par | Chave no conector local. O provedor decide a visibilidade da oferta na etapa DSP |
| G · `/v3/contractnegotiations`, `/request`, `/{id}`, `/{id}/state`, `/{id}/agreement`, `/{id}/terminate` (sufixos da coleção) | Comprador inicia e acompanha negociações locais. Encerramento deve exigir permissão de operação | Chave local. O conector trata estados e acordo. Falta evidência de escopo por operador e objeto |
| G · `/v3/contractagreements` com `/request`, `/{id}`, `/{id}/negotiation` | Partes e auditores autorizados consultam acordos no próprio conector | Chave local. Há registros separados nas duas bases e exemplo de leitura do mesmo acordo nas duas pontas |
| G · `/v3/transferprocesses` e sufixos `/request`, `/{id}`, `/{id}/state`, `/terminate`, `/suspend`, `/resume`, `/deprovision` (ações sob o ID) | Operador autorizado inicia a transferência do acordo e gerencia seu processo | Chave local. O control plane associa processo e acordo. Autorizações de consulta e mudança de estado por objeto precisam de ensaio |
| G · `/wrapper/ui/pages/…` e `/wrapper/use-case-api/…` | UI e integrações do participante. O cliente contém POST em `create-data-offer`, GET em `catalog-page/data-offers`, POST em `catalog-page/contract-negotiations` e `contract-agreement-page/initiate-transfer-v2`, GET em `transfer-history-page` (sob `/wrapper/ui/pages/`) | Mesma fronteira de gestão e chave do painel. Aplicar autorização de função e recurso também aos wrappers. Referência estática da UI em `.next/static/chunks/6880-53746d5837df0c5a.js:1` |
| G · `/v3/secrets`, `/v3/edrs` e operações de cofre da UI | Serviço autorizado administra segredos e referências de acesso a dados. Operador de catálogo não precisa de gestão do cofre | Prefixo e credencial de gestão. Esquema de resposta e permissões específicas não foram exercitados. Limitar metadados de credenciais a quem precisa deles |
| D · `/catalog/request`, `/catalog/datasets/{id}` | Conector consumidor pede catálogo ou dataset ao fornecedor | Mock IAM no DSP. A política de acesso da oferta deve filtrar a resposta para aquele participante, inclusive na consulta individual |
| D · `/negotiations/` (pedido, oferta e mensagens por ID, incluindo acordo, verificação, eventos e término) | Conectores das duas partes conduzem a negociação | Mock IAM. Control plane destinatário deve conferir contraparte, oferta, política, ID e transição permitida |
| D · `/transfers/` (pedido e processo por ID, início, conclusão, suspensão e término) | Conectores das partes coordenam o processo de um acordo | Mock IAM. Autorizar no control plane por acordo, par e estado. Um estado final local não autentica um POST no receptor |
| D · `/.well-known/dspace-version` sob a base do controlador | Descoberta de versão do protocolo pelo par | Controlador presente na imagem. Confirmar URL registrada e regras de acesso na implantação |
| `/api/public` → 11005 e `/api/proxy` → 11006, redes D | Consumidor ou serviço autorizado usa a operação de data plane prevista no modo contratado | Nginx/Caddy encaminham. Validar no data plane a credencial de acesso correspondente, escopo e expiração. O teste Push não demonstra a autorização de um Pull/proxy |
| R · GET `/telemetria.csv` → fonte:8080 | Somente data plane encarregado de ler a amostra | Arquivo montado somente leitura e acessível na rede provider. Sem autenticação da leitura configurada (`L/compose.yaml:22–31`) |
| R · POST `/receber` → receptor:8081 | Somente remetente autorizado para a entrega de B | Roteador limita tamanho e encaminha. Aplicação valida caminho, método e CSV. Nenhuma das duas camadas associa o pedido a participante, contrato ou transferência (`L/rotas.conf:27–38`, `L/receptor.py:12–39`) |

Os endpoints de gestão têm semântica diferente das mensagens DSP mesmo quando ambos tratam o mesmo acordo. Os nomes de participantes, IDs de objetos, aliases DNS e a lista de contrapartes pré-configuradas orientam a seleção e o roteamento. A prova de identidade e a decisão de acesso precisam ocorrer em cada lado. O inventário de binários também revelou controladores alpha de catálogo, acordos e políticas. Confirmar com o manifesto de rotas habilitadas na VM quais versões e wrappers respondem, inclusive rotas legadas (API9).

## Detalhe dos achados na base auditada e critérios de aceite

### 01 · A chave de gestão chega ao navegador — laboratório média, rede compartilhada alta (API2, API5)

**Confirmado por configuração e imagem, com observação anterior no navegador.** A mesma variável alimenta `NEXT_PUBLIC_MANAGEMENT_API_KEY` e `edc.api.auth.key`. A UI usa a base relativa e o cliente contém o cabeçalho `X-Api-Key`. Caddy encaminha a requisição de gestão para 11002, sem autenticação do operador ou injeção de segredo no proxy. O conector seleciona `management-iam-api-key`. A chave protege o listener contra clientes sem a credencial. Qualquer pessoa admitida ao painel recebe a credencial do participante e pode reutilizar seu alcance administrativo. Ver `C/compose.consumer.yaml:18–20,33–35`, `Z/compose.consumer.yaml:18–20,33–35`, `C/Caddyfile:2–9` e `docs/progresso-10-12-2026/README.md:14`.

**Correção e verificação.** Restringir o listener de gestão à rede administrativa. Usar login individual e sessão com autorização no servidor, encaminhando apenas operações permitidas. Rotacionar as chaves já distribuídas. Conferir em sessão de teste que HTML, configuração pública, bundles e tráfego do navegador não contêm o segredo, que a chave antiga é recusada e que perfil de consulta não publica ofertas nem inicia entregas. Registrar somente resultado e papel.

### 02 · O receptor aceita telemetria sem autenticar o remetente — laboratório média, rede compartilhada alta (API1, API2, API10)

**Confirmado por código e teste.** O Nginx aplica caminho e limite de corpo. O receptor verifica método e estrutura antes da gravação. Ambos aceitam o POST sem identidade de aplicação. Um serviço com alcance de rede pode produzir um arquivo tido como entrega legítima. O efeito dispensa acesso à gestão. Ver `L/rotas.conf:27–38`, `L/receptor.py:12–39`, `L/teste_http.py:18–27`.

**Correção e verificação.** Autenticar o data plane com mTLS ou token curto de emissor confiável com audiência para B. Autorizar o remetente para o acordo, ativo e processo esperados antes de aceitar o conteúdo. Fechar o caminho direto que contorne o verificador. Em fixture, aceitar a entrega esperada e recusar credencial ausente, expirada, de outro par ou para outro processo, inclusive no listener interno. Conferir que a recusa preserva o recibo e o arquivo anteriores.

### 03 · IAM simulado e transporte HTTP — laboratório baixa, rede compartilhada alta (API2, API8, API9)

**Confirmado por configuração.** `C/compose.consumer.yaml:42–49` e `Z/compose.consumer.yaml:42–49` definem o par inicial, `sovity-mock-iam`, ID, protocolo HTTP e URLs DSP e pública. A gestão usa mecanismo próprio (01). `C/Caddyfile:1–9` escuta em 80. `L/rotas.conf:17–36` encaminha HTTP. O override do provedor histórico também anuncia HTTP em `Z/compose.provider-lan.yaml:3–11`. Esses arquivos não configuram certificados ou terminação TLS. O guia trata IAM e TLS produtivos como pendentes em `Infra/README.md:438–440`. Se o trajeto for compartilhado sem proteção adicional, a identidade declarada não oferece a garantia de um emissor de confiança e dados ou credenciais em trânsito podem ser lidos ou alterados por quem controla o caminho.

**Correção e verificação.** Separar perfis de demonstração e implantação. Configurar identidade verificável por participante, confiança, audiência, validade e rotação. Proteger cada trecho entre domínios administrativos, inclusive callbacks, fonte e receptor. Nas VMs, conferir cadeia TLS, SAN e renovação, rejeição de par desconhecido, credencial vencida e conexão desprotegida. Verificar que a gestão continua restrita pela rede, mesmo com certificado válido.

### 04 · Permissões por participante e recurso sem evidência negativa — laboratório baixa, rede compartilhada alta condicional (API1, API3, API5, API6)

**Controle existente e limite da evidência.** Cada participante tem seu conector e banco. A oferta associa ativo, política de acesso e política de contratação. O roteiro admite publicação irrestrita para o piloto. A negociação concluída produziu o mesmo acordo nos dois lados e o Push foi iniciado a partir desse acordo. Esses registros comprovam o caso permitido. Falta matriz efetiva de papéis e testes de negação para política, campos privados do ativo, acordo alheio, transição de processo e alteração do destino. A falha de isolamento é hipótese de alto impacto, não um acesso cruzado demonstrado. Ver `docs/progresso-25-11-2026/README.md:90–104,225–235,383–387`, `C/compose.consumer.yaml:24–35,50–66` e `../dataspace-senai-main/docs/alteracoes-onboarding.md:84–88`.

**Correção e verificação.** Definir direitos de curador, comprador e auditor por participante e conferir a política do ativo na listagem e na consulta por ID. Vincular cada acordo ao provedor, consumidor e ativo, cada processo ao acordo e cada transição ao papel previsto. Usar fixtures com B permitido e A excluído. Conferir catálogo filtrado, leitura e escrita por ID, negociação e transferência recusadas para A, campos privados ausentes nas respostas, nenhuma mutação lateral. Conferir também duplicação de operações sensíveis e quotas por identidade.

### 05 · Entrega repetida substitui o arquivo e perde a correlação — laboratório média, rede compartilhada alta (API6, API10)

**Confirmado por código e topologia.** `L/receptor.py:8,35–44` escreve em um temporário fixo e usa `replace` no mesmo diretório. Com um único processo WSGI síncrono, os pedidos são atendidos em série e o nome final muda atomicamente após a validação. Repetir bytes idênticos gera outro 200 e outra gravação, com o mesmo conteúdo final. Uma entrega válida diferente substitui integralmente a anterior. O teste faz duas entregas idênticas (`L/teste_http.py:21–23`). Não há chave de idempotência, versão, histórico local nem garantia de durabilidade após falha de energia. Com escritores concorrentes no mesmo diretório, o nome temporário compartilhado permite colisão ou falha ao renomear.

O usuário sem privilégios do receptor e o código montado para leitura limitam o processo. O resultado fica em `/tmp` na camada do contêiner e se perde com sua recriação. O handler não altera o PostgreSQL do EDC. Acordos e históricos anteriores podem continuar no volume mesmo quando seus bytes já foram substituídos. Um POST direto não cria registro de transferência EDC. Logs HTTP e um hash calculado depois não ligam, por si, aquela versão ao processo que a entregou. Ver `L/compose.yaml:32–43`, `L/README.md:47–53,66`, `C/compose.consumer.yaml:63–66`.

**Correção e verificação.** Persistir conteúdo por entrega e recibo com participante autenticado, acordo, processo, horário, tamanho e hash. Impor unicidade por identidade e ID da entrega. Repetição idêntica recupera o recibo, divergência gera conflito. Usar temporário exclusivo, publicação atômica e recuperação consistente entre arquivo e registro. Definir retenção, acesso, expurgo e cópias de segurança. Testar duas entregas legítimas distintas, retries simultâneos e reinício entre gravação e recibo. Conferir bytes de ambas, unicidade dos recibos, restauração após recriação e expurgo no prazo.

### 06 · Fonte, contraparte e destino HTTP configuráveis — laboratório média, rede compartilhada alta condicional (API7, API10)

**Confirmado o fluxo configurável.** O operador informa origem GET, endereço DSP e destino POST, com opção de cabeçalhos e autenticação. A rede Docker limita a descoberta entre participantes e a fonte de ensaio é somente leitura. A lista de contrapartes da UI é pré-configuração. Falta evidência de lista permitida por participante e recurso, controle de redirecionamentos, resolução DNS e política de saída no conector/VM. Uma configuração indevida pode fazer o conector consultar serviço interno ou enviar dados e credenciais para destino não aprovado. SSRF explorável não foi demonstrada. Ver `docs/progresso-25-11-2026/README.md:225–229,241–256,316–329`, `L/README.md:45–48`, `C/compose.consumer.yaml:42–47`.

**Correção e verificação.** Associar origens e destinos aprovados ao participante e ao acordo. Aplicar regras de esquema, endereço resolvido, porta, caminho e método no servidor e na saída de rede. Revalidar a cada redirecionamento ou desabilitá-lo. Usar referências a segredos com escopo para a origem correta. Testar com dois serviços fictícios, um permitido e outro fora da política, incluindo redirecionamento. Conferir que só o autorizado recebeu conexão, corpo ou cabeçalhos.

### 07 · O limite por CSV protege o tamanho, mas faltam validação semântica e orçamento por remetente — laboratório baixa, rede compartilhada média (API4, API10)

**Confirmado por código.** `L/rotas.conf:29–36` limita a 1 MiB e faz buffering. `L/receptor.py:20–33` exige tamanho positivo até 1 MiB, leitura do total declarado, UTF-8, CSV estrito, cabeçalho exato, ao menos uma linha e quatro colunas por linha. O WSGI depende do tamanho fornecido pelo servidor. O proxy acomoda o envio em blocos no caminho testado. Faltam checagens de tipo de mídia, timestamp, valores numéricos, faixas e status. Um CSV estruturalmente válido pode contaminar indicadores. Com um servidor síncrono e sem quota por identidade configurada, requisições repetidas ou lentas também podem atrasar entregas legítimas.

**Correção e verificação.** Acordar formato, unidades, domínios e limites de linhas/campos com quem produz a telemetria. Aplicar timeouts, limite de concorrência e quota por remetente, mantendo o limite de bytes nos dois pontos. Verificar fronteiras de tamanho, corpo incompleto, campos inválidos e um lote legítimo em blocos. Confirmar rejeição antes da publicação e disponibilidade para um segundo remetente dentro de sua quota.

### 08 · Ciclo de vida dos segredos e das imagens — laboratório baixa, rede compartilhada média (API8, API9)

**Confirmado por configuração.** `Infra/README.md:163–179` documenta geração de chave e senha por participante no pacote histórico e preservação de um `.env` existente. Na cópia, os modelos carregam valores de teste (`C/consumidorb.env.example:8–9`, `C/provedor.env.example:9–10`). Credenciais chegam por ambiente à UI, conector e banco conforme sua função. Impressão de configuração e debug remoto estão desativados. Um operador com acesso às configurações resolvidas, backups ou inspeção do contêiner pode ter acesso aos segredos. Modelos reutilizados ou tags móveis podem levar credenciais de teste ou componentes diferentes para outra implantação. Ver `C/compose.consumer.yaml:16–35,48–56`, `L/compose.yaml:2–3,32–34`, `infra_OPCUA/simulador/Dockerfile:1–3`.

**Correção e verificação.** Manter segredos independentes por serviço e ambiente, arquivos restritos e referências a cofre quando suportadas. Impedir início do perfil compartilhado com credencial de exemplo. Conferir permissões, rotação e recuperação sem incluir valores nos registros. Fixar digests aprovados, resolver dependências transitivas e avaliar os artefatos implantados com base de avisos datada. Comparar os digests da VM e registrar aplicabilidade e versão corrigida antes de priorizar CVEs.

## Exposição efetiva e evidência pendente nas VMs

| Item | Laboratório da cópia | ZIP histórico e verificação necessária |
|---|---|---|
| Borda de gestão | Caddy publicado em 127.0.0.1 e Nginx interparticipantes com filtro de prefixo. O 404 vale para o roteador. O Caddy interno encaminha gestão | `Z/compose.consumer.yaml:5–8` publica por padrão 22000:80 sem IP de bind. `Z/Caddyfile:1–9` atende UI, gestão e DSP no mesmo listener. Há potencial de acesso pelas interfaces do host sujeitas às regras de rede. Apurar binds IPv4/IPv6, publicação Docker, ACLs de host/VLAN e acesso administrativo em A e B |
| Provedor | Reutiliza Compose de participante com perfil próprio. Portas internas e bancos ficam dentro das redes do projeto | `Z/compose.provider-lan.yaml:1–11` muda anúncios e pares. Depende do Compose base instalado no DS-CORE (`Infra/README.md:269–296`). O endereço anunciado não prova o bind. Conferir base e overrides efetivos, serviços antigos na porta 22000 e qualquer publicação direta de 11002, 11003, 11005, 11006 ou banco |
| Entrega, identidade e TLS | Roteador, fonte e receptor definidos em `L/compose.yaml:5–48`. HTTP até B. A separação depende também de quem pode conectar cargas às bridges | O ZIP contém o conector de consumo e override do provedor. Não fornece o handler de B nem a borda TLS implantada. Levantar receptor real, listener, proxies, autenticação, regras de saída e armazenamento. Confirmar o que é alcançável de cada segmento e registrar certificados e políticas em vigor |

**Evidência de aceite operacional.** Por VM, registrar versão/digest, serviços e portas publicados, redes anexadas, listeners e filtragem efetiva no caminho Docker e no firewall externo. Validar somente rotas previstas a partir da rede administrativa, rede do par e segmento comum com identidades de teste. Registrar origem, rota, resultado esperado/obtido e identidade lógica. Redigir resultados agregados, sem exportar ambiente, chaves ou payloads reais. Até essa conferência, a exposição na LAN é condicional.

## Testes e dependências da primeira rodada

Nesta rodada, o Compose 5.8.1 validou silenciosamente os três modelos (provedor, A e B) com o override de laboratório. O projeto HTTP descartável subiu com imagens locais e os três serviços ficaram saudáveis. `L/teste_http.py:18–28` passou com **200** para os dois POSTs válidos (tamanho conhecido e em blocos), **400** para corpo vazio e cabeçalho errado, **405** para GET em B e **404** para gestão pelo roteador. Após os pedidos rejeitados, o arquivo gravado e a fonte de 3.153 bytes tinham SHA-256 `dcd538e03c9a46367a03385ada75e2a54a19462635574cd397a6f7e471d6d90e`. O projeto foi encerrado. A negociação FINALIZED e a transferência COMPLETED são evidência histórica. Conformidade por recurso, repetição divergente, concorrência e queda durante a gravação foram avaliadas por inspeção, sem ensaio dinâmico nesta rodada.

Referências exatas do cache local. As tags são as declaradas em `C/compose.consumer.yaml:3,16,22,51`, `L/compose.yaml:3,33` e `infra_OPCUA/simulador/Dockerfile:1`. Uma tag pode resolver outro digest em outra VM.

| Artefato | Digest SHA-256 local |
|---|---|
| ghcr.io/sovity/edc-ce:16.8.1 | `c8033df70a847ed4635c3a145e68642e2e8ce35f984d7c211b49472e04ff5a52` |
| ghcr.io/sovity/edc-ce-ui:16.8.1 | `03aec9d12c05c8ac69ed7cd92e9964393103f46eb1bdfd9a09f99ec8f68e0602` |
| caddy:2.8 | `226d1f059b75399fe19182893c7184591c07b97afc8dfcf44eeb80c9a77a530f` |
| postgres:17-alpine | `69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67` |
| nginxinc/nginx-unprivileged (digest fixado no Compose) | `b5047b9b76845eac124358373c6852377c52e4b05834a47647e955dd91cb8f1e` |
| python:3.12-slim (Python 3.12.16) | `5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016` |
| dataspace-onboarding-opcua-maquina-sim:latest (build local da cópia) | `c0f90367876dd803b99f36935846bab28f4c1bb04233e0c5fd0da8960b498313` |

O receptor importa apenas a biblioteca padrão (`L/receptor.py:3–6`). O simulador em `vinícios` instala `asyncua` sem versão em `infra_OPCUA/simulador/Dockerfile:3`. O Dockerfile homônimo da cópia fixa 2.2.0, versão confirmada no build local. A versão instalada e os transitivos de uma VM exigem inventário próprio. Não foram encontrados pip-audit, Safety, OSV-Scanner, Trivy, Grype ou Docker Scout locais. A imagem de Gitleaks disponível trata segredos, não CVEs de dependências. Sem resultado de scanner para priorizar ou declarar os artefatos livres de vulnerabilidades.

## Varredura da rodada de correções

Em 10/12/2026 (São Paulo), o Trivy 0.77.0 examinou imagens no daemon local, com a base de vulnerabilidades de 11/12/2026 01:20 UTC e base Java baixada para o ensaio. O executável foi conferido contra o checksum da distribuição. Foram baixadas as bases públicas e os componentes necessários ao build. O scanner analisou o código e as imagens localmente. A contagem abaixo deduplica por identificador dentro de cada imagem e considera a maior severidade do identificador. Um advisory GHSA e seu eventual alias CVE podem contar separadamente.

| Imagem examinada | Crítica | Alta | Média | Baixa | Indeterminada |
|---|---:|---:|---:|---:|---:|
| Caddy 2.8 (histórico) | 6 | 75 | 83 | 19 | 7 |
| Caddy 2.11.9 (novo) | 0 | 6 | 11 | 5 | 7 |
| EDC CE 16.8.1 | 1 | 14 | 20 | 6 | 0 |
| EDC CE UI 16.8.1 | 3 | 49 | 80 | 45 | 17 |
| Nginx fixado | 1 | 20 | 14 | 30 | 0 |
| PostgreSQL 17 Alpine | 1 | 25 | 31 | 3 | 6 |
| Python 3.12 slim do receptor | 0 | 15 | 45 | 44 | 15 |
| Simulador do onboarding | 0 | 15 | 45 | 44 | 15 |
| Simulador reconstruído | 0 | 15 | 40 | 43 | 15 |

**Decisões após triagem.** A substituição do Caddy retirou seis identificadores críticos do resultado da imagem. Os alertas de PKI/SCEP da versão anterior exigem funções que o Caddyfile deste laboratório não habilita. O alerta CVE-2026-31789 é específico de 32 bits e o ensaio usou amd64. A imagem nova ainda tem alertas altos. No Nginx, o digest candidato da série stable manteve os avisos anteriores e acrescentou dez, inclusive quatro críticos. A branch conservou o digest original. Avaliar a presença e o uso do decodificador Brotli (CVE-2026-111497) no EDC e Nginx e homologar builds corrigidos.

Na UI, o aviso CVE-2026-75604 para Next.js descreve hospedagem Windows, enquanto a imagem examinada é Linux. Os avisos GHSA-2464-fhr4-w9xw e GHSA-2xp9-vwfh-vxw4 exigem revisar o otimizador de imagens e os formatos habilitados. Priorizar a atualização compatível da UI antes de expor o painel. No conector, o scanner apresentou resultado Alpine sem inventário conclusivo das bibliotecas sombreadas do JAR. Solicitar SBOM do fornecedor. No PostgreSQL, a detecção crítica de Go pertence a `gosu`, que altera o usuário do processo. O achado do scanner não demonstra uso de TLS pelo binário nesse fluxo.

O scan da imagem inicial do simulador atribuiu seis avisos ao pip 25.0.1. Uma primeira tentativa de apenas atualizar o pip trouxe novos avisos nos seus componentes internos e foi descartada. O runtime final usa um ambiente virtual sem pip, AMD64, ID local `sha256:c9717a320f5598b041757c6630b4a11d838ad448b515128ed1ae456b7d21f2f8`. A análise final de pacotes Python desse runtime não apontou vulnerabilidades. Os achados Debian continuam na tabela. A imagem padrão usada pelo receptor ainda contém o pip da base, embora o handler use só a biblioteca padrão.

<details>
<summary>Identificadores que desapareceram entre as imagens comparadas</summary>

**Caddy** — 177 identificadores deixaram de ser detectados. 16 identificadores passaram a aparecer no resultado novo. A comparação é por imagem, sem inferir explorabilidade.

- CRITICAL · CVE-2024-24790, CVE-2025-44005, CVE-2025-68121, CVE-2026-30836, CVE-2026-31789, CVE-2026-33186
- HIGH · CVE-2024-12797, CVE-2024-34156, CVE-2024-45337, CVE-2024-45338, CVE-2025-15467, CVE-2025-22869, CVE-2025-26519, CVE-2025-47913, CVE-2025-59530, CVE-2025-61726, CVE-2025-61729, CVE-2025-69421, CVE-2026-107891, CVE-2026-111943, CVE-2026-22184, CVE-2026-24051, CVE-2026-25679, CVE-2026-25681, CVE-2026-27136, CVE-2026-27145, CVE-2026-27586, CVE-2026-27587, CVE-2026-27588, CVE-2026-27590, CVE-2026-28387, CVE-2026-28388, CVE-2026-28389, CVE-2026-28390, CVE-2026-32280, CVE-2026-32281, CVE-2026-32283, CVE-2026-32286, CVE-2026-33811, CVE-2026-33814, CVE-2026-33818, CVE-2026-34986, CVE-2026-39820, CVE-2026-39821, CVE-2026-39822, CVE-2026-39828, CVE-2026-39829, CVE-2026-39830, CVE-2026-39831, CVE-2026-39832, CVE-2026-39835, CVE-2026-39836, CVE-2026-39883, CVE-2026-40200, CVE-2026-42499, CVE-2026-42504, CVE-2026-42508, CVE-2026-45135, CVE-2026-46597, CVE-2026-46600, CVE-2026-4878, CVE-2026-52844, CVE-2026-52845, CVE-2026-56851, CVE-2026-56852, CVE-2026-56853, CVE-2026-56854, CVE-2026-56858, CVE-2026-56859, CVE-2026-56860, CVE-2026-56862, CVE-2026-63209, CVE-2026-78667, CVE-2026-78669, CVE-2026-84304, CVE-2026-84445, CVE-2026-97031, GHSA-hrxh-6v49-42gf
- MEDIUM · CVE-2024-24789, CVE-2024-24791, CVE-2024-34155, CVE-2024-34158, CVE-2024-45336, CVE-2024-53259, CVE-2024-58251, CVE-2025-0913, CVE-2025-22866, CVE-2025-22870, CVE-2025-22871, CVE-2025-22872, CVE-2025-22873, CVE-2025-27144, CVE-2025-4673, CVE-2025-47906, CVE-2025-47907, CVE-2025-47911, CVE-2025-47912, CVE-2025-47914, CVE-2025-58181, CVE-2025-58183, CVE-2025-58185, CVE-2025-58187, CVE-2025-58188, CVE-2025-58189, CVE-2025-58190, CVE-2025-61723, CVE-2025-61724, CVE-2025-61725, CVE-2025-61727, CVE-2025-61728, CVE-2025-61730, CVE-2025-64702, CVE-2025-66406, CVE-2025-69419, CVE-2025-71405, CVE-2025-9230, CVE-2025-9231, CVE-2026-114437, CVE-2026-25680, CVE-2026-27142, CVE-2026-27171, CVE-2026-27585, CVE-2026-27589, CVE-2026-31790, CVE-2026-32282, CVE-2026-32288, CVE-2026-32289, CVE-2026-39823, CVE-2026-39825, CVE-2026-39826, CVE-2026-39827, CVE-2026-39833, CVE-2026-39834, CVE-2026-40898, CVE-2026-42502, CVE-2026-42505, CVE-2026-42506, CVE-2026-42507, CVE-2026-45692, CVE-2026-46598, CVE-2026-52846, CVE-2026-56855, CVE-2026-56866, CVE-2026-6042, CVE-2026-77281, CVE-2026-78659, CVE-2026-78660, CVE-2026-78662, CVE-2026-78663, CVE-2026-81869, CVE-2026-84303, CVE-2026-94439, CVE-2026-94440, CVE-2026-94448, CVE-2026-97030, CVE-2026-97032, GHSA-gx7w-56w6-g48x
- LOW · CVE-2024-13176, CVE-2024-45341, CVE-2025-15468, CVE-2025-46394, CVE-2025-58186, CVE-2025-66199, CVE-2025-68160, CVE-2025-69418, CVE-2025-69420, CVE-2025-9232, CVE-2026-22795, CVE-2026-22796, CVE-2026-26958, CVE-2026-27139, CVE-2026-40097, CVE-2026-41889, CVE-2026-55458, CVE-2026-56857, CVE-2026-81870
- UNKNOWN · CVE-2026-39824

**Simulador** — 6 identificadores deixaram de ser detectados. 0 identificadores passaram a aparecer no resultado novo. A comparação é por imagem, sem inferir explorabilidade.

- MEDIUM · CVE-2025-8869, CVE-2026-13346, CVE-2026-3219, CVE-2026-6357, CVE-2026-8643
- LOW · CVE-2026-1703

</details>

## Aceite do perfil corrigido

Os três modelos de participante passaram por `docker compose config --quiet`. O simulador reconstruído executou o cliente de leitura cinco vezes com o processo sem privilégios. Os seis testes de regressão do receptor passaram. Uma cópia de teste que aceitava conteúdo divergente para um ID já usado falhou na verificação de conflito, como esperado. Gitleaks também concluiu a varredura da árvore final sem alerta.

No Docker local, o roteador retornou 401 para o POST sem credencial, 200 para entrega válida com tamanho declarado e para retry em blocos, e 409 para conteúdo divergente no mesmo lote. Na gestão, UI autenticada e dashboard retornaram 200, a UI anônima retornou 401, a gestão sem o cabeçalho personalizado retornou 403 e a gestão pelo roteador de pares retornou 404.

No primeiro Push pelo EDC, B retornou 415. A fonte Nginx anunciava `application/octet-stream` e o data plane enviava o tipo da fonte. O perfil corrigido declara `text/csv` em `Infra/laboratorio/fonte.conf:4–7`. Com os conectores 16.8.1 e o receptor autenticado, B encontrou a oferta, a negociação atingiu `FINALIZED` e o Push atingiu `COMPLETED`. O recibo associado ao acordo preservou os 3.153 bytes da amostra, SHA-256 `dcd538e03c9a46367a03385ada75e2a54a19462635574cd397a6f7e471d6d90e`. O aceite usou gestão via API, dois participantes, uma oferta de teste permissiva e dados fictícios. As VMs e a autorização negativa por participante continuam fora desse resultado.

## Proposta de PRs pequenos em ordem de prioridade

1. **Bloquear o perfil de demonstração nas VMs compartilhadas.** Inventariar binds, listeners e credenciais efetivos. Rotacionar chaves históricas e validar isolamento de gestão a partir dos segmentos autorizados.
2. **Adicionar TLS e identidade federada por participante.** Validar certificados, audiência, emissor, revogação e callbacks. Remover mock IAM do perfil compartilhado.
3. **Vincular autorização e entrega ao estado do EDC.** Emitir credencial curta para participante, ativo, acordo, processo e receptor. Revogar ao cancelar o processo. Testar par excluído, expiração e troca de objeto.
4. **Autorizar funções administrativas e destinos.** Separar perfis de curadoria, compra e auditoria. Aplicar allowlist por acordo a origens, destinos e redirecionamentos. Incluir testes de negação nas APIs v3, wrappers e DSP.
5. **Homologar imagens corrigidas por componente.** Começar pela UI e pelo conector. Obter SBOM Java e testar migração, políticas e HTTP Push. Revisar alertas residuais do proxy, banco e runtimes, fixar transitivos e repetir a varredura em CI.
6. **Fechar o ciclo dos recibos e da telemetria.** Definir faixas de engenharia por ativo, quota por participante, expurgo e backup. Testar restauração após falha e correlação do histórico com o processo EDC.
