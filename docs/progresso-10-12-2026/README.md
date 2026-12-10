# Dataspace SENAI — Progresso de 10/12/2026

## Resumo

Validamos no Docker local o fluxo de dados fictícios do provedor para o Consumidor B pelo Sovity EDC CE 16.8.1. Iniciamos a auditoria defensiva das APIs e pausamos a rodada após as verificações locais de gestão e recebimento.

## Avanços do dia

| Etapa | Resultado |
|---|---|
| Simulador OPC UA | Confirmamos leituras de temperatura, RPM e status. O cliente passou a resolver o namespace por URI e também funcionou quando o servidor atribuiu um índice diferente. |
| Negociação | B encontrou a oferta no catálogo do provedor. A negociação chegou a `FINALIZED` e o mesmo acordo apareceu nos dois conectores. |
| Transferência | O HTTP Push chegou a `COMPLETED`. O receptor gravou os 3.153 bytes do CSV fictício, iguais aos da fonte. |
| Auditoria local | A gestão exigiu a chave configurada e a UI entregou essa mesma credencial de teste ao navegador. O teste de recebimento confirmou os controles atuais de método e formato. |
| Encerramento | Encerramos os serviços e redes dedicados à auditoria ao pausar os trabalhos. |

## Escopo das evidências

Os testes usaram a cópia local do laboratório derivada de `main` no SHA `ee2cd894f8ceb74f3ba610d4ef71bfab431f120b`. Os resultados se referem ao Docker local com dados fictícios. A auditoria das permissões e da exposição nas VMs, assim como o relatório técnico da rodada, segue pendente.
