# Dataspace SENAI — Progresso de 09/12/2026

## Resumo

Validamos o fluxo **simulador OPC UA → coleta em CSV → publicação no Provedor → negociação e transferência para o Consumidor B**. Também começamos a editar o frontend localmente e gravamos um vídeo demonstrando os conectores e a negociação de contratos.

## Avanços do dia

| Etapa | Resultado |
|---|---|
| Simulador OPC UA | Executamos o simulador localmente no Windows com Python e `asyncua`. O coletor leu temperatura, RPM e estado da máquina. |
| Exportação para CSV | Geramos o arquivo `telemetria.csv` com 60 leituras simuladas. Cada linha contém o horário da coleta e os valores lidos. |
| Publicação no Provedor | Disponibilizamos o CSV pelo Nginx na rede Docker do conector e publicamos a oferta `telemetria-csv-teste`. |
| Negociação e entrega | O Consumidor B encontrou a oferta no catálogo do Provedor, negociou o contrato e recebeu o CSV via **HTTP Push**. |
| Frontend | Iniciamos a edição local da interface para diferenciar visualmente o Provedor e os Consumidores A e B. Discutimos a publicação das imagens pelo GitHub Actions como etapa futura. |

O teste com o simulador validou a leitura por OPC UA e a geração do CSV. A coleta efetiva no piso industrial ainda depende do acesso ao servidor da Mecatrônica e da identificação da variável que será usada.

## Evidências da transferência

- O Nginx do Provedor retornou `200 OK` ao servir `telemetria.csv`.
- O receptor do Consumidor B registrou um `POST /receber`, gravou **3.153 bytes** e respondeu `200 OK`.
- O arquivo recebido foi salvo em `/tmp/telemetria-recebida.csv`.

~~~csv
coletado_em,temperatura,rpm,status
2026-12-09T18:26:47.644106+00:00,67.8,1507,RODANDO
~~~

## Vídeo de demonstração

Gravamos um vídeo mostrando os conectores em funcionamento, a consulta ao catálogo e a negociação de contratos pelo painel.

## Próximos passos

1. Conectar o coletor ao servidor OPC UA do piso industrial e gerar um CSV com leituras reais.
2. Repetir a transferência pelo EDC com o CSV do piso e testar a importação em uma tabela de telemetria no PostgreSQL.
3. Continuar a personalização do frontend e testar a publicação de uma versão da interface em uma VM antes de aplicar nas demais.
