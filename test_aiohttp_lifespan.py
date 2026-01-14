#!/usr/bin/env python3
"""使用aiohttp的lifespan管理器测试"""
from dataclasses import dataclass
from mcp.server.fastmcp import FastMCP, Context
from contextlib import asynccontextmanager
from typing import AsyncIterator
import aiohttp

# 创建应用上下文
@dataclass
class AppContext:
    session: aiohttp.ClientSession

# 定义lifespan管理器
@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:
    """管理aiohttp会话生命周期"""
    session = aiohttp.ClientSession()
    try:
        yield AppContext(session=session)
    finally:
        await session.close()

# 创建FastMCP服务器，使用lifespan
mcp = FastMCP(
    "Aiohttp Lifespan Test Server",
    lifespan=app_lifespan
)

@mcp.tool()
async def hello(name: str, ctx: Context) -> str:
    """Say hello to someone"""
    app_context = ctx.request_context.lifespan_context
    session = app_context.session
    return f"Hello, {name}! Session: {session}"

if __name__ == "__main__":
    mcp.run()