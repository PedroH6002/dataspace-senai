# Dataspace SENAI

O [laboratório local](Infra/laboratorio/README.md) conecta provedor e consumidores Sovity EDC para negociar e entregar telemetria fictícia. A [auditoria de segurança](docs/auditoria-seguranca-apis.md) registra os controles testados e os bloqueadores para dados reais.

O simulador OPC UA inicia com `docker compose -f infra_OPCUA/docker-compose.simulador.yml up -d --build`. A porta 4840 fica no loopback do host. O cliente de leitura pode ser executado no próprio contêiner com `docker compose -f infra_OPCUA/docker-compose.simulador.yml exec -T maquina-sim python teste_cliente.py`.

O [guia das VMs](Infra/README.md) acompanha o pacote histórico.
