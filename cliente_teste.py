"""Sobe o servidor_mcp.py via stdio, chama as tools e imprime um envelope JSON."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVIDOR = Path(__file__).with_name("servidor_mcp.py")


async def chamar(session: ClientSession, nome: str, argumentos: dict):
    resultado = await session.call_tool(nome, argumentos)
    if resultado.isError:
        raise RuntimeError(f"{nome} falhou: {resultado.content[0].text}")
    return resultado


async def main() -> dict:
    # sys.executable: o servidor roda no mesmo Python (e .venv) deste cliente.
    params = StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            criar = await chamar(session, "criar_tarefa", {"titulo": "tarefa via mcp"})
            listar = await chamar(session, "listar_tarefas", {})

            return {
                "tools": [t.name for t in tools.tools],
                "criar_resultado": json.loads(criar.content[0].text),
                # Uma lista chega em vários blocos de texto (um por item);
                # o conteúdo estruturado traz a lista inteira em "result".
                "listar_resultado": listar.structuredContent["result"],
            }


if __name__ == "__main__":
    print(json.dumps(asyncio.run(main())))
