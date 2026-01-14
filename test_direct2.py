#!/usr/bin/env python3
"""直接测试MCP服务器初始化 - 捕获stderr"""
import asyncio
import json
import subprocess
import sys

async def test_server():
    """测试服务器"""
    cmd = ["/Users/liuzhi/Desktop/notest-l1/.venv/bin/python3", "-m", "osm_mcp_server"]
    
    print(f"启动服务器: {' '.join(cmd)}")
    
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
    # 等待服务器启动
    await asyncio.sleep(2)
    
    # 读取所有stderr输出（非阻塞）
    async def read_stderr():
        while True:
            line = await proc.stderr.readline()
            if not line:
                break
            print(f"stderr: {line.decode().strip()}", file=sys.stderr)
    
    # 启动stderr读取任务
    stderr_task = asyncio.create_task(read_stderr())
    
    # 发送初始化请求
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {}
            },
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }
    
    print(f"发送初始化请求")
    proc.stdin.write(json.dumps(init_request).encode() + b'\n')
    await proc.stdin.drain()
    
    # 读取响应（增加超时时间）
    try:
        response_line = await asyncio.wait_for(
            proc.stdout.readline(),
            timeout=60  # 增加到60秒
        )
        
        if response_line:
            response = json.loads(response_line.decode())
            print(f"收到响应: {json.dumps(response, indent=2)}")
        else:
            print("没有收到响应")
    except asyncio.TimeoutError:
        print("超时：60秒内未收到响应")
    finally:
        proc.terminate()
        await proc.wait()
        stderr_task.cancel()

if __name__ == "__main__":
    asyncio.run(test_server())