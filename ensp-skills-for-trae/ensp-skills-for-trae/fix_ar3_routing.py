# -*- coding: utf-8 -*-
"""
修复AR3的路由配置
"""
import socket
import time
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def configure_device(port, commands, device_name):
    """配置单个设备，多次输入 sys 确保进入系统视图"""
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
        
        print("进入系统视图（多次发送 sys 命令）...")
        for i in range(3):
            print(f"  发送 sys 命令 (第 {i+1} 次)...")
            sock.sendall(b'sys\n')
            time.sleep(1)
            try:
                output = sock.recv(4096)
                decoded = output.decode('gbk', errors='ignore')
                print(f"    响应: {decoded[:100]}")
                if 'Enter system view' in decoded or f'[{device_name}]' in decoded:
                    print("    ✓ 已进入系统视图!")
                    break
            except socket.timeout:
                pass
        
        for cmd in commands:
            print(f"执行命令: {cmd}")
            sock.sendall((cmd + '\n').encode('ascii'))
            time.sleep(1.5)
            
            try:
                output = sock.recv(4096)
                decoded = output.decode('gbk', errors='ignore')
                print(f"  响应: {decoded[:200]}")
                
                if 'Continue? [Y/N]' in decoded or '[Y/N]' in decoded:
                    print("  检测到确认提示，发送 y...")
                    sock.sendall(b'y\n')
                    time.sleep(1.5)
                    try:
                        confirm_output = sock.recv(4096)
                        print(f"  确认响应: {confirm_output.decode('gbk', errors='ignore')[:200]}")
                    except socket.timeout:
                        pass
                
                if 'Error' in decoded or 'Unrecognized' in decoded:
                    print(f"  [WARN] 可能有错误")
                    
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
        time.sleep(8)
        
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
    print("="*60)
    print("修复AR3的路由配置")
    print("="*60)
    
    # 给AR3添加到AR2的静态路由
    ar3_commands = [
        "ip route-static 10.1.12.0 255.255.255.0 10.1.23.2",
    ]
    
    # 给AR2添加到AR3的路由（已经有了，但再确认一下）
    ar2_commands = [
        "ip route-static 10.1.34.0 255.255.255.0 10.1.23.3",
    ]
    
    # 配置AR2和AR3
    configure_device(2001, ar2_commands, "AR2")
    configure_device(2002, ar3_commands, "AR3")
    
    # 等待路由表更新
    print(f"\n{'='*60}")
    print("等待路由表更新 (5秒)...")
    print(f"{'='*60}")
    time.sleep(5)
    
    # 测试连通性
    print(f"\n{'='*60}")
    print("重新测试连通性")
    print(f"{'='*60}")
    print("\n--- AR2 -> AR4 环回口 ---")
    test_ping(2001, "4.4.4.4")
    print("\n--- AR3 -> AR1 环回口 ---")
    test_ping(2002, "1.1.1.1")
    print("\n--- AR1 -> AR4 环回口 ---")
    test_ping(2000, "4.4.4.4")
    print("\n--- AR4 -> AR1 环回口 ---")
    test_ping(2003, "1.1.1.1")


if __name__ == "__main__":
    main()
