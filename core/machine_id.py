"""
Hardware-bound Machine ID Generator for Windows & Cross-Platform
Generates a stable, unique Machine ID formatted like:
MCH-82A7-X91K-P54D
Bound to physical motherboard, Windows MachineGuid, CPU, and MAC address.
"""

import os
import sys
import uuid
import hashlib

def get_windows_machine_guid() -> str:
    """Read Windows MachineGuid from registry."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as key:
            guid, _ = winreg.QueryValueEx(key, "MachineGuid")
            return str(guid).strip()
    except Exception:
        return ""

def get_motherboard_uuid() -> str:
    """Retrieve motherboard UUID using PowerShell CIM or wmic."""
    if sys.platform != "win32":
        return ""
    try:
        import subprocess
        # Modern PowerShell Get-CimInstance is standard on Windows 10/11/Server
        cmd = 'powershell -NoProfile -Command "(Get-CimInstance -ClassName Win32_ComputerSystemProduct).UUID"'
        out = subprocess.check_output(cmd, shell=True, timeout=3, stderr=subprocess.DEVNULL).decode().strip()
        if out and len(out) > 5 and "Get-CimInstance" not in out:
            return out
    except Exception:
        pass
    return ""

def get_cpu_info() -> str:
    """Retrieve CPU processor ID."""
    if sys.platform != "win32":
        return ""
    try:
        import subprocess
        cmd = 'powershell -NoProfile -Command "(Get-CimInstance -ClassName Win32_Processor).ProcessorId"'
        out = subprocess.check_output(cmd, shell=True, timeout=3, stderr=subprocess.DEVNULL).decode().strip()
        if out and len(out) > 3:
            return out
    except Exception:
        pass
    return ""

def get_machine_id() -> str:
    """
    Generate hardware-fingerprinted Machine ID.
    Format: MCH-XXXX-XXXX-XXXX
    """
    components = []
    
    # 1. Windows MachineGuid (unique per OS installation)
    guid = get_windows_machine_guid()
    if guid:
        components.append(guid)
        
    # 2. Motherboard UUID
    mb_uuid = get_motherboard_uuid()
    if mb_uuid:
        components.append(mb_uuid)
        
    # 3. CPU Processor ID
    cpu = get_cpu_info()
    if cpu:
        components.append(cpu)
        
    # 4. Primary MAC Address
    try:
        node = uuid.getnode()
        components.append(str(node))
    except Exception:
        pass
        
    # Fallback if in restricted sandbox or container
    if not components:
        components.append(os.environ.get("COMPUTERNAME", "DEFAULT_DEVICE"))
        
    raw_fingerprint = "::".join(components)
    digest = hashlib.sha256(raw_fingerprint.encode("utf-8")).hexdigest().upper()
    
    # Format: MCH-XXXX-XXXX-XXXX
    return f"MCH-{digest[0:4]}-{digest[4:8]}-{digest[8:12]}-{digest[12:16]}"

if __name__ == "__main__":
    mid = get_machine_id()
    print(f"Detected Machine ID: {mid}")

