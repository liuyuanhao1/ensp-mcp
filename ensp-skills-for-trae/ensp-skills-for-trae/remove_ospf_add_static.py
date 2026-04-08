# -*- coding: utf-8 -*-
"""
删除 OSPF，配置静态路由，使 AR1 和 AR2 环回口互通
"""
import socket
import time
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def configure_device(port, commands, device_name):
    """配置单个设备"""
    print(f"\n{'='*50}")
    print(f"配置 {device_name} (端口 {port})")
    print(f"{'='*50}")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect(("127.0.0.1", port))
        print("[OK] 连接成功")
        
        time.sleep(1)
        sock.sendall(b'\n')
        time.sleep(0.5)
        
        try:
            sock.recv(1024)
        except socket.timeout:
            pass
        
        for _ in range(2):
            sock.sendall(b'quit\n')
            time.sleep(0.3)
            try:
                sock.recv(1024)
            except socket.timeout:
                pass
        
        print("进入系统视图...")
        sock.sendall(b'system-view\n')
        time.sleep(1)
        try:
            sock.recv(4096)
        except socket.timeout:
            pass
        
        for cmd in commands:
            print(f"执行命令: {cmd}")
            sock.sendall((cmd + '\n').encode('ascii'))
            time.sleep(1)
            try:
                output = sock.recv(4096)
                decoded = output.decode('gbk', errors='ignore')
                if 'Error' in decoded or 'Unrecognized' in decoded:
                    print(f"  [WARN] 可能有错误: {decoded[:100]}")
            except socket.timeout:
                pass
        
        print("保存配置...")
        sock.sendall(b'quit\n')
        time.sleep(0.5)
        sock.sendall(b'save\n')
        time.sleep(1)
        sock.sendall(b'y\n')
        time.sleep(2)
        
        try:
            sock.recv(4096)
        except socket.timeout:
            pass
        
        sock.close()
        print(f"[OK] {device_name} 配置完成")
        return True
        
    except Exception as e:
        print(f"[FAIL] {device_name} 配置失败: {e}")
        return False


def test_ping(source_port, target_ip):
    """从源设备 ping 目标 IP"""
    print(f"\n{'='*50}")
    print(f"测试连通性: 从端口 {source_port} ping {target_ip}")
    print(f"{'='*50}")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(15)
        sock.connect(("127.0.0.1", source_port))
        
        time.sleep(1)
        sock.sendall(b'\n')
        time.sleep(0.5)
        
        for _ in range(2):
            sock.sendall(b'quit\n')
            time.sleep(0.3)
        
        print(f"发送 ping {target_ip}...")
        sock.sendall(f'ping {target_ip}\n'.encode('ascii'))
        time.sleep(5)
        
        try:
            output = sock.recv(8192)
            decoded = output.decode('gbk', errors='ignore')
            print(f"\nPing 结果:\n{decoded}")
            
            if "Reply" in decoded or "!" in decoded or "成功" in decoded:
                print("\n[OK] Ping 成功!")
                return True
            else:
                print("\n[WARN] Ping 可能失败")
                return False
        except socket.timeout:
            print("[FAIL] 等待响应超时")
            return False
        finally:
            sock.close()
            
    except Exception as e:
        print(f"[FAIL] Ping 测试失败: {e}")
        return False


def main():
    print("开始配置：删除 OSPF，配置静态路由")
    
    # AR1 配置
    ar1_commands = [
        "undo ospf 1",
        "interface LoopBack 0",
        "ip address 1.1.1.1 255.255.255.255",
        "quit",
        "ip route-static 2.2.2.2 255.255.255.255 10.0.12.2",
    ]
    
    # AR2 配置
    ar2_commands = [
        "undo ospf 1",
        "interface LoopBack 0",
        "ip address 2.2.2.2 255.255.255.255",
        "quit",
        "ip route-static 1.1.1.1 255.255.255.255 10.0.12.1",
    ]
    
    # AR3 配置（仅删除 OSPF）
    ar3_commands = [
        "undo ospf 1",
    ]
    
    # AR4 配置（仅删除 OSPF）
    ar4_commands = [
        "undo ospf 1",
    ]
    
    # 配置所有设备
    results = []
    results.append(("AR1", configure_device(2000, ar1_commands, "AR1")))
    results.append(("AR2", configure_device(2001, ar2_commands, "AR2")))
    results.append(("AR3", configure_device(2002, ar3_commands, "AR3")))
    results.append(("AR4", configure_device(2003, ar4_commands, "AR4")))
    
    # 汇总结果
    print(f"\n{'='*50}")
    print("配置汇总")
    print(f"{'='*50}")
    for name, ok in results:
        status = "✓ 成功" if ok else "✗ 失败"
        print(f"{name}: {status}")
    
    # 测试连通性
    print(f"\n{'='*50}")
    print("测试 AR1 -> AR2 环回口连通性")
    print(f"{'='*50}")
    test_ping(2000, "2.2.2.2")
    
    print(f"\n{'='*50}")
    print("测试 AR2 -> AR1 环回口连通性")
    print(f"{'='*50}")
    test_ping(2001, "1.1.1.1")


if __name__ == "__main__":
    main()
