#!/usr/bin/env python3
"""使用SSE传输协议的FastMCP测试"""
from mcp.server.fastmcp import FastMCP

# 创建一个简单的FastMCP服务器
mcp = FastMCP("SSE Test Server")

@mcp.tool()
async def hello(name: str) -> str:
    """Say hello to someone"""
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run(transport="sse")