#!/usr/bin/env python3
"""简单的MCP服务器测试"""
import subprocess
import json
import time

def test_server():
    """测试服务器"""
    # 启动服务器
    proc = subprocess.Popen(
        ["/Users/liuzhi/Desktop/notest-l1/.venv/bin/osm-mcp-server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # 等待服务器启动
    time.sleep(2)
    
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
    
    print("发送初始化请求...")
    proc.stdin.write(json.dumps(init_request) + "\n")
    proc.stdin.flush()
    
    # 读取响应（设置超时）
    try:
        # 使用非阻塞方式读取
        import select
        import sys
        
        print("等待响应...")
        ready, _, _ = select.select([proc.stdout], [], [], 30)
        
        if ready:
            response = proc.stdout.readline()
            print(f"收到响应: {response}")
            
            if response:
                try:
                    response_data = json.loads(response)
                    print(f"解析后的响应: {json.dumps(response_data, indent=2)}")
                    
                    # 发送initialized通知
                    initialized_notification = {
                        "jsonrpc": "2.0",
                        "method": "notifications/initialized"
                    }
                    
                    print("发送initialized通知...")
                    proc.stdin.write(json.dumps(initialized_notification) + "\n")
                    proc.stdin.flush()
                    
                    # 发送list_tools请求
                    list_tools_request = {
                        "jsonrpc": "2.0",
                        "id": 2,
                        "method": "tools/list"
                    }
                    
                    print("发送list_tools请求...")
                    proc.stdin.write(json.dumps(list_tools_request) + "\n")
                    proc.stdin.flush()
                    
                    # 读取响应
                    ready, _, _ = select.select([proc.stdout], [], [], 30)
                    if ready:
                        tools_response = proc.stdout.readline()
                        print(f"收到工具列表响应: {tools_response}")
                        
                        if tools_response:
                            tools_data = json.loads(tools_response)
                            print(f"解析后的工具列表: {json.dumps(tools_data, indent=2)}")
                            
                            if "result" in tools_data and "tools" in tools_data["result"]:
                                tools = tools_data["result"]["tools"]
                                print(f"\n✅ 成功获取到 {len(tools)} 个工具")
                                for tool in tools:
                                    print(f"  - {tool.get('name')}: {tool.get('description', '')}")
                except json.JSONDecodeError as e:
                    print(f"JSON解析错误: {e}")
            else:
                print("没有收到响应")
        else:
            print("30秒内没有收到响应")
            
            # 读取stderr看看有什么错误
            proc.terminate()
            stderr_output = proc.stderr.read()
            if stderr_output:
                print(f"stderr: {stderr_output}")
    except Exception as e:
        print(f"错误: {e}")
    finally:
        proc.terminate()
        proc.wait()

if __name__ == "__main__":
    test_server()