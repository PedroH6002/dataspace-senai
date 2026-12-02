import asyncio
import random
from asyncua import Server, ua


async def main():
    server = Server()
    await server.init()
    server.set_endpoint("opc.tcp://0.0.0.0:4840/maquina")
    server.set_server_name("Maquina Simulada SENAI")

    idx = await server.register_namespace("http://senai.dataspace/maquina")

    maquina = await server.nodes.objects.add_object(idx, "Maquina1")

    # NodeIds fixos em texto: ns=<idx>;s=Temperatura, etc.
    temperatura = await maquina.add_variable(ua.NodeId("Temperatura", idx), "Temperatura", 25.0)
    rpm = await maquina.add_variable(ua.NodeId("RPM", idx), "RPM", 1500)
    status = await maquina.add_variable(ua.NodeId("Status", idx), "Status", "RODANDO")

    print(f"Servidor OPC UA no ar. Namespace index = {idx}", flush=True)

    async with server:
        while True:
            t = round(random.uniform(60, 85), 1)
            r = random.randint(1400, 1600)
            await temperatura.write_value(t)
            await rpm.write_value(r)
            await status.write_value("ALARME" if t > 82 else "RODANDO")
            print(f"temp={t} rpm={r}", flush=True)
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())