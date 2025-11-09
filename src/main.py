import os
import asyncio
from dotenv import load_dotenv
from openmcp import MCPServer, tool
from .tool_db_description import tool_db_description

load_dotenv()
PORT = int(os.getenv("SERVER_PORT", 8000))

server = MCPServer("db-description-server")

with server.binding():
    @tool
    def db_description_tool(prompt: str, params: dict) -> dict:
        return tool_db_description({"prompt": prompt, "params": params})

if __name__ == "__main__":
    asyncio.run(server.serve(port=PORT)) 
