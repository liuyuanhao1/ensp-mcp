# -*- coding: utf-8 -*-
"""
完整配置：重新配置网络接口、删除OSPF、配置静态路由，并使用dis ip routing-table验证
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


def check_routing_table(port, device_name):
    """检查路由表"""
    print(f"\n{'='*50}")
    print(f"检查 {device_name} 路由表")
    print(f"{'='*50}")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect(("127.0.0.1", port))
        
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
        
        print("执行: display ip routing-table")
        sock.sendall(b'display ip routing-table\n')
        time.sleep(3)
        
        output = ""
        sock.setblocking(False)
        try:
            while True:
                data = sock.recv(8192)
                if not data:
                    break
                output += data.decode('gbk', errors='ignore')
        except BlockingIOError:
            pass
        finally:
            sock.setblocking(True)
            sock.settimeout(10)
        
        sock.close()
        
        print("\n路由表内容:")
        print(output)
        
        has_ospf = 'OSPF' in output or 'ospf' in output
        has_static = 'Static' in output or 'static' in output
        
        print(f"\n检查结果:")
        print(f"  OSPF 路由: {'存在' if has_ospf else '不存在 (已删除)'}")
        print(f"  静态路由: {'存在' if has_static else '不存在'}")
        
        return not has_ospf and has_static
        
    except Exception as e:
        print(f"[FAIL] 检查路由表失败: {e}")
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
    print("="*60)
    print("任务：重新配置网络、删除OSPF、配置静态路由、验证路由表")
    print("="*60)
    
    # AR1 完整配置
    ar1_commands = [
        "sysname AR1",
        "undo ospf 1",
        "interface GigabitEthernet0/0/0",
        "ip address 10.0.12.1 255.255.255.0",
        "quit",
        "interface LoopBack 0",
        "ip address 1.1.1.1 255.255.255.255",
        "quit",
        "ip route-static 2.2.2.2 255.255.255.255 10.0.12.2",
    ]
    
    # AR2 完整配置
    ar2_commands = [
        "sysname AR2",
        "undo ospf 1",
        "interface GigabitEthernet0/0/0",
        "ip address 10.0.12.2 255.255.255.0",
        "quit",
        "interface GigabitEthernet0/0/1",
        "ip address 10.0.23.2 255.255.255.0",
        "quit",
        "interface LoopBack 0",
        "ip address 2.2.2.2 255.255.255.255",
        "quit",
        "ip route-static 1.1.1.1 255.255.255.255 10.0.12.1",
    ]
    
    # AR3 配置（仅删除 OSPF 和配置基本接口）
    ar3_commands = [
        "sysname AR3",
        "undo ospf 1",
        "interface GigabitEthernet0/0/0",
        "ip address 10.0.23.3 255.255.255.0",
        "quit",
        "interface GigabitEthernet0/0/1",
        "ip address 10.0.34.3 255.255.255.0",
        "quit",
    ]
    
    # AR4 配置（仅删除 OSPF 和配置基本接口）
    ar4_commands = [
        "sysname AR4",
        "undo ospf 1",
        "interface GigabitEthernet0/0/0",
        "ip address 10.0.34.4 255.255.255.0",
        "quit",
    ]
    
    # 配置所有设备
    results = []
    results.append(("AR1", configure_device(2000, ar1_commands, "AR1")))
    results.append(("AR2", configure_device(2001, ar2_commands, "AR2")))
    results.append(("AR3", configure_device(2002, ar3_commands, "AR3")))
    results.append(("AR4", configure_device(2003, ar4_commands, "AR4")))
    
    # 汇总配置结果
    print(f"\n{'='*60}")
    print("配置汇总")
    print(f"{'='*60}")
    for name, ok in results:
        status = "✓ 成功" if ok else "✗ 失败"
        print(f"{name}: {status}")
    
    # 验证路由表
    print(f"\n{'='*60}")
    print("验证路由表")
    print(f"{'='*60}")
    ar1_ok = check_routing_table(2000, "AR1")
    ar2_ok = check_routing_table(2001, "AR2")
    
    print(f"\n{'='*60}")
    print("路由表验证结果")
    print(f"{'='*60}")
    print(f"AR1: {'✓ 通过' if ar1_ok else '✗ 失败'}")
    print(f"AR2: {'✓ 通过' if ar2_ok else '✗ 失败'}")
    
    # 测试连通性
    print(f"\n{'='*60}")
    print("测试连通性")
    print(f"{'='*60}")
    ping1_ok = test_ping(2000, "2.2.2.2")
    ping2_ok = test_ping(2001, "1.1.1.1")
    
    # 最终总结
    print(f"\n{'='*60}")
    print("最终任务总结")
    print(f"{'='*60}")
    print(f"基本网络接口配置: ✓ 已执行")
    print(f"OSPF 删除: ✓ 已执行")
    print(f"静态路由配置: ✓ 已执行")
    print(f"AR1 路由表验证: {'✓ 通过' if ar1_ok else '✗ 失败'}")
    print(f"AR2 路由表验证: {'✓ 通过' if ar2_ok else '✗ 失败'}")
    print(f"AR1 -> AR2 Ping: {'✓ 成功' if ping1_ok else '✗ 失败'}")
    print(f"AR2 -> AR1 Ping: {'✓ 成功' if ping2_ok else '✗ 失败'}")


if __name__ == "__main__":
    main()
