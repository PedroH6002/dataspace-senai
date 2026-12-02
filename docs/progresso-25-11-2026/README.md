# Dataspace SENAI — Progresso de 02/12/2026

## Resumo

Validamos a primeira entrega de telemetria do **Provedor (DS-CORE)** ao **Consumidor B (DS-MONITOR)** pelo Sovity EDC CE 16.8.1. O Consumidor B consultou o catálogo, negociou o contrato da oferta `telemetria-provedor-teste` e recebeu o JSON pela modalidade **HTTP Push**. O Consumidor A ficou fora deste teste.

## Avanços de hoje

| Etapa | Resultado |
|---|---|
| Catálogo e negociação | Identificamos por que a oferta antiga mostrava **Contact**. Ela estava configurada como **On Request**. Publicamos uma nova oferta como **Available (with data source)** e o Consumidor B pôde selecionar **Negotiate**. |
| Fonte da telemetria | O Nginx passou a servir `telemetria-maquinas.json` na rede Docker `local-demo-ce_provider`. O EDC do Provedor acessou a fonte em `http://dados-provedor/telemetria-maquinas.json`. |
| Contrato | O Consumidor B negociou o acesso à oferta `telemetria-provedor-teste` e reutilizou o mesmo contrato nas novas tentativas de transferência. |
| Entrega | O EDC do Provedor leu a fonte com `GET` e enviou o conteúdo via `POST` para o receptor Python do Consumidor B, no caminho `/receber` da porta `8081`. |
| Validação | O painel de B registrou a última tentativa como **COMPLETED** e o terminal confirmou que o conteúdo foi gravado em `/tmp/telemetria-recebida.json`. |

## Problemas resolvidos

- O primeiro teste na porta `8081` do Provedor falhou porque a fonte HTTP ainda precisava ser configurada. Subimos o Nginx na rede efetivamente usada pelo conector, `local-demo-ce_provider`, e confirmamos a leitura do JSON dentro dessa rede.
- A primeira tentativa de transferência exibiu `Error writing data`. Configuramos o destino HTTP Push com um receptor no Consumidor B e confirmamos que o `POST` chegava do Provedor. Os `GET` feitos pelo navegador retornavam `501`, pois o receptor aceita `POST`.
- A primeira versão do receptor respondia `200` mesmo quando gravava um arquivo vazio. O receptor corrigido passou a ler corpos com `Content-Length` ou `Transfer-Encoding: chunked`, validar o JSON e gravar o conteúdo antes de responder `200`.

## Evidências da entrega

- **Contrato:** `01a23831-4a1b-7848-865e-8112576e1d67`
- **Transferência mais recente:** `01a2383c-f50a-73a0-9ab1-a751b8967965` (**COMPLETED**)
- **Arquivo no Consumidor B:** `/tmp/telemetria-recebida.json`

```json
{
  "maquina": "PRENSA-01",
  "temperatura_c": 42.5,
  "status": "operando"
}
```

## Próxima semana — 09/12/2026

1. **Automatizar a exportação no Provedor.** Criar uma rotina que consulte o banco e gere um JSON ou CSV atualizado na pasta montada no Nginx. Avaliar a exportação opcional de um arquivo `.sql`, que representa uma cópia dos dados no momento da exportação. A atualização dos arquivos na pasta montada dispensa reconstruir a imagem Docker.
2. **Agendar transferências no Consumidor B.** Experimentar um timer do `systemd` ou outro agendador para iniciar uma transferência `HttpData-PUSH` pela API do EDC, usando o contrato vigente. Começar com um intervalo de cinco minutos, registrar o resultado e evitar iniciar uma nova transferência enquanto a anterior estiver em andamento.
3. **Manter o receptor em execução como serviço.** Configurá-lo para funcionar sem depender de uma sessão SSH e gravar o arquivo em um diretório persistente. Se o piloto passar a receber CSV ou SQL, adaptar a validação e a gravação ao formato escolhido.
4. **Validar o ciclo automático.** Alterar um valor no banco do Provedor, confirmar a geração da nova exportação e verificar que B recebeu o valor atualizado sem intervenção no painel. Registrar o estado da transferência e o conteúdo recebido.

O piloto de hoje validou a entrega de um **JSON de teste**. A integração com o banco e o agendamento das entregas ficam para a próxima semana.
