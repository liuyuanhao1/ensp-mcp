# -*- coding: utf-8 -*-
"""
查看和解析 eNSP 设备配置
"""
import socket
import time
import sys
import re

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def get_device_config(port, device_name):
    """获取设备配置"""
    print(f"\n{'='*60}")
    print(f"获取 {device_name} (端口 {port}) 配置")
    print(f"{'='*60}")
    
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
        
        print("执行: display current-configuration")
        sock.sendall(b'display current-configuration\n')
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
        return output
        
    except Exception as e:
        print(f"[FAIL] 获取配置失败: {e}")
        return None


def parse_config(config_text, device_name):
    """解析配置并提取关键信息"""
    print(f"\n{'='*60}")
    print(f"{device_name} 配置解析")
    print(f"{'='*60}")
    
    if not config_text:
        print("无配置内容")
        return
    
    hostname = "未知"
    hostname_match = re.search(r'sysname\s+(\S+)', config_text)
    if hostname_match:
        hostname = hostname_match.group(1)
    
    interfaces = []
    for match in re.finditer(r'interface\s+(\S+)', config_text):
        if match:
            interfaces.append(match.group(1))
    
    ospf_info = ""
    ospf_match = re.search(r'ospf\s+(\d+)', config_text)
    if ospf_match:
        ospf_info = f"OSPF 进程 {ospf_match.group(1)}"
    
    ip_addresses = []
    for match in re.finditer(r'ip\s+address\s+(\S+)\s+(\S+)', config_text):
        ip_addresses.append(f"{match.group(1)}/{match.group(2)}")
    
    static_routes = []
    for match in re.finditer(r'ip\s+route-static\s+(\S+)\s+(\S+)\s+(\S+)', config_text):
        static_routes.append(f"{match.group(1)}/{match.group(2)} -> {match.group(3)}")
    
    print(f"主机名: {hostname}")
    print(f"\n接口列表: {', '.join(interfaces) if interfaces else '无'}")
    print(f"\nIP 地址: {', '.join(ip_addresses) if ip_addresses else '无'}")
    print(f"\nOSPF: {ospf_info if ospf_info else '未配置'}")
    print(f"\n静态路由: {', '.join(static_routes) if static_routes else '无'}")
    
    return {
        'hostname': hostname,
        'interfaces': interfaces,
        'ip_addresses': ip_addresses,
        'ospf': ospf_info,
        'static_routes': static_routes
    }


def main():
    devices = [
        ("AR1", 2000),
        ("AR2", 2001),
        ("AR3", 2002),
        ("AR4", 2003),
    ]
    
    all_configs = {}
    
    for name, port in devices:
        config = get_device_config(port, name)
        if config:
            print(f"\n配置内容预览:\n{config[:500]}...")
            parsed = parse_config(config, name)
            all_configs[name] = parsed
    
    print(f"\n{'='*60}")
    print("网络配置总览")
    print(f"{'='*60}")
    
    for name, data in all_configs.items():
        print(f"\n{name}:")
        print(f"  主机名: {data['hostname']}")
        print(f"  接口数: {len(data['interfaces'])}")
        print(f"  IP地址数: {len(data['ip_addresses'])}")
        print(f"  OSPF: {data['ospf'] or '无'}")
        print(f"  静态路由: {len(data['static_routes'])} 条")


if __name__ == "__main__":
    main()
