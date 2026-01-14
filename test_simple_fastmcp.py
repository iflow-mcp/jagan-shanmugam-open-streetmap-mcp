#!/usr/bin/env python3
"""简化的FastMCP测试"""
from mcp.server.fastmcp import FastMCP

# 创建一个简单的FastMCP服务器，不使用lifespan
mcp = FastMCP("Simple Test Server")

@mcp.tool()
async def hello(name: str) -> str:
    """Say hello to someone"""
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run()