import asyncio
from asyncua import Client


async def main():
    async with Client("opc.tcp://localhost:4840/maquina") as c:
        temp = c.get_node("ns=2;s=Temperatura")
        rpm = c.get_node("ns=2;s=RPM")
        status = c.get_node("ns=2;s=Status")
        for _ in range(5):
            print(await temp.read_value(), await rpm.read_value(), await status.read_value())
            await asyncio.sleep(1)


asyncio.run(main())