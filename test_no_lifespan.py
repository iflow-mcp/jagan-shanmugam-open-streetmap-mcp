#!/usr/bin/env python3
"""不使用lifespan管理器的FastMCP测试"""
from mcp.server.fastmcp import FastMCP

# 创建FastMCP服务器，不使用lifespan
mcp = FastMCP("No Lifespan Test Server")

@mcp.tool()
async def hello(name: str) -> str:
    """Say hello to someone"""
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run()