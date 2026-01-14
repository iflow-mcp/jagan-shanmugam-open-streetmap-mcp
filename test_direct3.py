#!/usr/bin/env python3
"""直接测试MCP服务器初始化 - 发送initialized通知"""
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
    
    # 读取响应
    try:
        response_line = await asyncio.wait_for(
            proc.stdout.readline(),
            timeout=30
        )
        
        if response_line:
            response = json.loads(response_line.decode())
            print(f"收到初始化响应: {json.dumps(response, indent=2)}")
            
            # 发送initialized通知
            initialized_notification = {
                "jsonrpc": "2.0",
                "method": "notifications/initialized"
            }
            
            print(f"发送initialized通知")
            proc.stdin.write(json.dumps(initialized_notification).encode() + b'\n')
            await proc.stdin.drain()
            
            # 等待一下
            await asyncio.sleep(1)
            
            # 发送list_tools请求
            list_tools_request = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list"
            }
            
            print(f"发送list_tools请求")
            proc.stdin.write(json.dumps(list_tools_request).encode() + b'\n')
            await proc.stdin.drain()
            
            # 读取响应
            tools_response_line = await asyncio.wait_for(
                proc.stdout.readline(),
                timeout=30
            )
            
            if tools_response_line:
                tools_response = json.loads(tools_response_line.decode())
                print(f"收到list_tools响应: {json.dumps(tools_response, indent=2)}")
                
                if "result" in tools_response and "tools" in tools_response["result"]:
                    tools = tools_response["result"]["tools"]
                    print(f"\n✅ 成功获取到 {len(tools)} 个工具")
                    for tool in tools:
                        print(f"  - {tool.get('name')}: {tool.get('description', '')}")
            else:
                print("没有收到list_tools响应")
        else:
            print("没有收到初始化响应")
    except asyncio.TimeoutError:
        print("超时：30秒内未收到响应")
    finally:
        proc.terminate()
        await proc.wait()
        stderr_task.cancel()

if __name__ == "__main__":
    asyncio.run(test_server())