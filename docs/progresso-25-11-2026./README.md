# Dataspace SENAI — contratação de dados entre empresas

## 1. Objetivo

Permitir que a Empresa A encontre, contrate e receba dados da Empresa B.

O DS-CORE deve atuar como operador do dataspace, oferecendo serviços de descoberta e governança conforme forem implementados.

Fornecedor e consumidor são papéis de uma operação. Uma empresa pode fornecer determinados dados e consumir outros.

Portanto, a máquina chamada “Consumidor B” pode atuar como fornecedora de dados para a Empresa A.

## 2. Organização dos participantes

| Máquina | IP | ID EDC previsto | Papel neste exemplo |
|---|---|---|---|
| DS-CORE | 10.189.87.232 | provider | Operador central desejado; atualmente executa um conector comum |
| Empresa A | 10.189.87.233 | consumer-a | Contrata e recebe os dados |
| Empresa B | 10.189.87.234 | consumer-b | Publica e fornece os dados |

Os IDs correspondem ao pacote de implantação preparado. Confira os valores reais no Dashboard de cada participante.

Interfaces:

- DS-CORE: http://10.189.87.232:11000/
- Empresa A: http://10.189.87.233:22000/
- Empresa B: http://10.189.87.234:22000/

## 3. Estado atual e papel do intermediário

A imagem apresentada mostra a Empresa A consultando uma oferta do DS-CORE:

- O navegador está em 10.189.87.233:22000.
- O fornecedor exibido é `provider`.
- O endpoint da oferta aponta para 10.189.87.232:11000.

Isso confirma uma consulta ao catálogo do DS-CORE. Ainda não comprova uma contratação ou transferência entre A e B.

### O que o DS-CORE faz atualmente

Ele executa um conector Sovity EDC, capaz de publicar ofertas, consultar outros conectores, negociar contratos e participar de transferências.

### O que precisa ser acrescentado para ser um intermediário central

Um conector comum não agrega automaticamente as ofertas das outras empresas.

Para oferecer um catálogo central, será necessário implementar ou integrar um serviço que:

1. Conheça os participantes.
2. Consulte seus catálogos.
3. Agregue os metadados das ofertas.
4. Apresente os resultados aos interessados.
5. Encaminhe a contratação ao participante fornecedor.

A lista de catálogos pré-configurados da interface representa atalhos para outros conectores. Ela não é, sozinha, um catálogo central agregado.

No primeiro teste, A pode consultar e contratar diretamente B. Depois, a descoberta central pode ser acrescentada ao DS-CORE.

Se os arquivos precisarem passar fisicamente pelo DS-CORE, será necessária uma configuração explícita de mediação/proxy. Isso é diferente de intermediar a descoberta.

## 4. O que significa “comprar dados” neste piloto

A contratação EDC gera um acordo de acesso aos dados conforme as políticas da oferta.

No ambiente atual, não foi implementado:

- Checkout.
- Cobrança.
- Confirmação de pagamento.
- Comissão do intermediário.
- Emissão de nota.

Um contrato EDC concluído não comprova pagamento. Uma compra comercial exige integração adicional.

## 5. Funções da interface

| Função | Responsabilidade |
|---|---|
| Dashboard | Mostra identidade, endpoints e indicadores do conector |
| Catalog Browser | Consulta ofertas publicadas por outros participantes |
| New Data Offer | Assistente para cadastrar dados e preparar/publicar uma oferta |
| Data Offers | Gerencia as ofertas publicadas pelo participante local |
| Assets | Gerencia os recursos e a configuração de suas fontes |
| Policies | Define regras de acesso e condições da oferta |
| Contracts | Mostra acordos resultantes das negociações |
| Transfer History | Mostra processos de transferência e seus estados |
| Vault Secrets | Gerencia segredos utilizados na autenticação de fontes e destinos |
| Knowledge Base | Abre a documentação externa |

### Objetos principais

**Asset:** descrição de um recurso, como a telemetria de uma máquina, incluindo sua fonte.

**Policy:** regra de acesso ou condição aplicada à contratação.

**Data Offer:** oferta que associa recursos e políticas para publicação.

**Catalog:** visão das ofertas disponíveis para quem consulta o participante.

**Contract Agreement:** acordo resultante de uma negociação bem-sucedida.

**Transfer Process:** operação de disponibilização ou entrega dos dados usando um acordo.

Cadastrar somente um Asset não garante que ele apareça no catálogo: também é necessário publicar a oferta correspondente.

## 6. Botões e informações da página da oferta

| Campo ou botão | Função |
|---|---|
| Participant ID | Identifica o participante fornecedor |
| Connector Endpoint | Endereço DSP usado para conversar com o fornecedor |
| Data Samples | Amostras dos dados, quando cadastradas |
| Reference Files | Documentação e arquivos de referência |
| Contact E-Mail Address | Endereço de contato |
| Preferred E-Mail Subject | Assunto sugerido para a mensagem |
| Open Mail Client | Abre o programa de e-mail do computador |
| Negotiate | Inicia a negociação de uma oferta contratual |

### Sobre o erro do Outlook

O aviso `olk.exe`, relacionado a `MSVCP140.dll`, apareceu quando o Windows tentou abrir o Outlook.

O botão **Open Mail Client** utiliza um link de e-mail. Ele não negocia um contrato EDC e não transfere dados.

O fluxo técnico de contratação utiliza **Negotiate** e as ofertas contratuais.

A presença de informações de contato, sozinha, não permite concluir se a oferta possui uma fonte conectada.

## 7. Tipos de oferta

| Tipo | Uso |
|---|---|
| Available — with data source | Fonte de dados conectada para o fluxo técnico de contratação e transferência |
| On Request — without data source | Divulgação de dados sob solicitação, com contato para combinar o fornecimento |

Na interface conferida, ofertas `ON_REQUEST` direcionam ao contato e não exibem a mesma aba de ofertas contratuais de uma fonte disponível.

Para o teste A contratando dados de B, utilize **Available — with data source**.

Se a oferta atual estiver como On Request, prepare uma oferta com uma fonte conectada. Se a interface não permitir alterar o tipo, crie uma nova oferta de teste.

## 8. Pré-requisitos

Os ambientes já estão preparados com Docker, Docker Compose e SSH.

Antes do teste:

1. A e B devem estar com seus conectores funcionando.
2. Cada participante deve anunciar seu próprio IP e porta.
3. A e B precisam alcançar os endpoints um do outro.
4. A comunicação deve funcionar também a partir das redes dos containers.
5. B precisa possuir uma fonte de dados acessível ao seu conector.
6. O destino da transferência precisa estar configurado.

Endpoints esperados:

Empresa A:

```text
http://10.189.87.233:22000/api/v1/dsp?participantId=consumer-a
```

Empresa B:

```text
http://10.189.87.234:22000/api/v1/dsp?participantId=consumer-b
```

Os conectores do piloto utilizam `sovity-mock-iam`. A integração com identidade real é uma etapa separada.

### Verificação básica da rede

Na sessão SSH de A:

```bash
curl -I --max-time 10 http://10.189.87.234:22000/
```

Na sessão SSH de B:

```bash
curl -I --max-time 10 http://10.189.87.233:22000/
```

Uma resposta HTTP comprova alcance dessa entrada. A consulta pelo Catalog Browser é necessária para testar o fluxo de catálogo do EDC.

Um GET diretamente em `/api/v1/dsp` pode retornar erro de método e não substitui essa consulta.

## 9. Etapa 1 — B prepara a fonte dos dados

A Empresa B deve disponibilizar uma fonte HTTP que seu conector consiga ler.

Exemplo de conteúdo:

```json
{
  "empresa": "Empresa B",
  "maquina": "PRENSA-01",
  "temperatura": 42.5,
  "unidade": "C"
}
```

Essa fonte pode ser uma API ou um servidor de arquivos.

Antes de cadastrar a oferta, confira:

- A URL retorna o JSON esperado.
- O conector de B consegue acessar essa URL.
- As credenciais necessárias estão configuradas.
- O método de leitura está correto, normalmente GET.

A URL da fonte é a origem dos dados. Ela não deve ser confundida com o endpoint DSP usado para negociar.

## 10. Etapa 2 — B publica uma oferta

No navegador da Empresa B:

1. Abra http://10.189.87.234:22000/.
2. Confira o ID do participante no Dashboard.
3. Entre em **New Data Offer**.
4. Informe um nome, como “Telemetria da Empresa B”.
5. Preencha a descrição e os metadados obrigatórios.
6. Selecione **Available — with data source**.
7. Escolha a fonte **REST-API Endpoint / HTTP**.
8. Informe a URL real da fonte JSON.
9. Configure o método GET.
10. Informe autenticação, caso a fonte exija.
11. Defina as políticas de acesso e contratação.
12. Publique a oferta.
13. Confira o resultado em **Data Offers**.

Para um primeiro teste controlado, a opção de publicação sem restrições simplifica a validação. Depois, configure as restrições que representam as condições reais de negócio.

O recurso também deve aparecer em Assets.

## 11. Etapa 3 — A consulta o catálogo de B

No navegador da Empresa A:

1. Abra http://10.189.87.233:22000/.
2. Entre em **Catalog Browser**.
3. Informe o endpoint de B:

```text
http://10.189.87.234:22000/api/v1/dsp?participantId=consumer-b
```

4. Se a tela separar os campos, use:

| Campo | Valor |
|---|---|
| Endpoint | http://10.189.87.234:22000/api/v1/dsp |
| Participant ID | consumer-b |

5. Execute a consulta.
6. Localize “Telemetria da Empresa B”.
7. Abra a oferta.
8. Confira que o fornecedor é `consumer-b` e o endpoint aponta para `.234`.

Se a oferta mostrar `provider` e `.232`, A está consultando o DS-CORE.

Um catálogo vazio pode indicar ausência de ofertas publicadas ou restrições de acesso. Erros de rede, autenticação ou protocolo precisam ser investigados nos logs.

## 12. Etapa 4 — A negocia o contrato

Ainda no painel da Empresa A:

1. Abra a oferta de B.
2. Procure **Negotiate** ou a aba **Contract Offers**.
3. Selecione a oferta contratual.
4. Leia as condições e políticas.
5. Marque a confirmação de aceite.
6. Confirme a negociação.
7. Aguarde o resultado.
8. Abra **Contracts** e localize o acordo.

No painel da Empresa B, confira o registro correspondente em Contracts.

Na demonstração, a negociação acontece entre os conectores conforme as políticas configuradas. Uma aprovação humana obrigatória exige um fluxo adicional quando necessário.

Se aparecer somente a opção de contato, confira se a oferta está como On Request.

Registre:

- ID do acordo.
- Participante consumidor: `consumer-a`.
- Participante fornecedor: `consumer-b`.
- Recurso contratado.
- Data e resultado da negociação.

## 13. Etapa 5 — Preparar o destino dos dados

Contrato e transferência são etapas diferentes.

No formulário da interface conferida, a opção de destino **HTTP / REST-API Endpoint** representa uma transferência HTTP PUSH.

Isso significa que os dados serão enviados para um receptor HTTP.

A Empresa A deve possuir um endpoint que:

- Seja alcançável pelo data plane do fornecedor.
- Aceite o método configurado, como POST.
- Receba o corpo da requisição.
- Armazene ou processe o conteúdo.
- Retorne uma resposta HTTP de sucesso.

O endereço de destino deve ser o receptor de A, não a URL da fonte JSON de B.

Fluxos PULL/HttpProxy têm uma configuração diferente, envolvendo o acesso disponibilizado pelo data plane. Não devem ser confundidos com esse destino HTTP PUSH.

## 14. Etapa 6 — A inicia a transferência

No painel da Empresa A:

1. Entre em **Contracts**.
2. Abra o acordo negociado com B.
3. Selecione **Initiate Transfer**.
4. Escolha o destino HTTP.
5. Informe a URL real do receptor da Empresa A.
6. Selecione o método aceito pelo receptor, por exemplo POST.
7. Configure autenticação e cabeçalhos, se necessários.
8. Inicie a transferência.
9. Acompanhe em **Transfer History**.

O caminho esperado é:

1. O conector de B lê a fonte.
2. O data plane processa a transferência.
3. O conteúdo é entregue ao receptor de A.
4. O receptor armazena ou processa os dados.

O formulário e os parâmetros devem corresponder à modalidade de transferência escolhida.

## 15. Etapa 7 — Confirmar a entrega

Para considerar o teste concluído:

- A transferência deve estar vinculada ao acordo correto.
- O histórico deve mostrar o resultado final da operação.
- O receptor de A deve comprovar o recebimento do conteúdo.
- O conteúdo recebido deve corresponder aos dados disponibilizados por B.

“Solicitação iniciada” não significa necessariamente “arquivo entregue”.

Um teste HTTP direto entre as máquinas ajuda a verificar rede e receptor, mas não comprova que a entrega aconteceu pelo EDC.

Guarde os IDs e as evidências para correlacionar contrato, transferência e conteúdo recebido.

## 16. Como o operador central entra no fluxo

Depois de validar a contratação direta A–B, o DS-CORE poderá receber uma camada de descoberta central.

Fluxo desejado:

1. B publica sua oferta em seu próprio conector.
2. O serviço central consulta o catálogo de B.
3. A pesquisa no portal central.
4. O portal apresenta a oferta e identifica B como fornecedor.
5. A inicia a contratação com o conector de B.
6. A transferência ocorre conforme a arquitetura definida.

O painel atual de um conector mostra as operações daquele conector. Ele não passa a mostrar todos os contratos A–B automaticamente.

Para um acompanhamento central, será necessária uma integração de metadados, eventos ou APIs, com as autorizações apropriadas.

## 17. Demandas e propostas comerciais

Um processo como “A publica uma demanda e B apresenta uma proposta” exige uma camada de aplicação adicional.

Exemplo de fluxo futuro:

1. A cadastra uma demanda.
2. B apresenta uma proposta.
3. As partes acertam as condições.
4. A aplicação comercial confirma aprovação ou pagamento.
5. O sistema inicia ou autoriza a contratação EDC.
6. O EDC executa a transferência.
7. O portal correlaciona demanda, proposta, contrato e entrega.

Esse processo não é criado pelo botão Open Mail Client.

## 18. Banco e registros de cada participante

Cada empresa mantém seu próprio PostgreSQL com os registros do conector.

A e B registram as informações locais de negociação, contrato e transferência. A comunicação entre participantes acontece pelas APIs EDC.

O banco do operador central, se existir um portal próprio, terá suas próprias funções de cadastro, descoberta e acompanhamento. Ele não substitui automaticamente os bancos dos conectores.

Hostname Linux, nome visual da empresa, ID EDC e papel em uma negociação são identificações diferentes.

## 19. Checklist para a documentação do teste

| Evidência | O que demonstra |
|---|---|
| Front de B acessível por A | Alcance da interface |
| Catálogo de B consultado por A | Descoberta EDC funcional |
| Oferta identifica consumer-b | Fornecedor correto |
| Contrato aparece em A e B | Negociação concluída |
| Transfer History registra o processo | Transferência acompanhada |
| Receptor de A comprova o conteúdo | Entrega dos dados |
| Portal central apresenta a oferta | Descoberta central, quando implementada |
| Comprovante comercial | Pagamento, quando houver integração comercial |

## 20. Referências

- Sovity EDC CE: https://github.com/sovity/edc-ce
- Demonstração: https://github.com/sovity/edc-ce/tree/main/docs/deployment-guide/goals/local-demo-ce
- Eclipse Dataspace Components: https://projects.eclipse.org/projects/technology.edc
- Conceito de catálogo federado: https://github.com/eclipse-edc/FederatedCatalog

O antigo repositório FederatedCatalog está arquivado. Para implementação, consulte os módulos atuais no repositório Connector.

## 21. Situação das validações

As imagens apresentadas comprovam que A acessou uma oferta do DS-CORE.

A implantação de B, a publicação de sua oferta, a negociação A–B, a entrega dos dados e o catálogo central ainda precisam ser executados e documentados pela equipe.
