#!/usr/bin/env python3
"""添加调试信息到server.py"""

# 读取文件
with open('src/osm_mcp_server/server.py', 'r') as f:
    content = f.read()

# 在lifespan管理器中添加调试信息
content = content.replace(
    'async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:',
    'async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:\n    print("DEBUG: app_lifespan called")'
)

content = content.replace(
    'osm_client = OSMClient()',
    'osm_client = OSMClient()\n    print("DEBUG: OSMClient created")'
)

content = content.replace(
    'await osm_client.connect()',
    'await osm_client.connect()\n    print("DEBUG: OSMClient connected")'
)

content = content.replace(
    'yield AppContext(osm_client=osm_client)',
    'yield AppContext(osm_client=osm_client)\n    print("DEBUG: AppContext yielded")'
)

# 在main函数中添加调试信息
content = content.replace(
    'def main():',
    'def main():\n    print("DEBUG: main called")'
)

content = content.replace(
    'server.mcp.run()',
    'print("DEBUG: calling mcp.run()")\n    server.mcp.run()'
)

# 写回文件
with open('src/osm_mcp_server/server.py', 'w') as f:
    f.write(content)

print("调试信息已添加")