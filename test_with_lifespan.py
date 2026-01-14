#!/usr/bin/env python3
"""使用lifespan管理器的FastMCP测试"""
from dataclasses import dataclass
from mcp.server.fastmcp import FastMCP, Context
from contextlib import asynccontextmanager
from typing import AsyncIterator

# 创建应用上下文
@dataclass
class AppContext:
    value: str

# 定义lifespan管理器
@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:
    """管理应用生命周期"""
    print("Lifespan: Starting")
    yield AppContext(value="test")
    print("Lifespan: Stopping")

# 创建FastMCP服务器，使用lifespan
mcp = FastMCP(
    "Lifespan Test Server",
    lifespan=app_lifespan
)

@mcp.tool()
async def hello(name: str, ctx: Context) -> str:
    """Say hello to someone"""
    app_context = ctx.request_context.lifespan_context
    return f"Hello, {name}! Context value: {app_context.value}"

if __name__ == "__main__":
    mcp.run()
