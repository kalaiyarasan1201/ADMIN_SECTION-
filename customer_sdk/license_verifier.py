"""
Customer Software Offline License Verifier (Python SDK)
--------------------------------------------------------
Drop this file into your customer application (e.g. Billing Software, POS, etc.)
This module contains ONLY the public key.
No internet connection required. 100% offline verification.
"""

import os
import sys
import time
import uuid
import struct
import base64
import hashlib
from typing import Tuple, Dict, Any, Optional

try:
    from cryptography.hazmat.primitives.asymmetric import ed25519
    from cryptography.exceptions import InvalidSignature
except ImportError:
    # If cryptography is not installed, provide helpful message
    ed25519 = None
    InvalidSignature = Exception

KEY_MAGIC = b"AK"
FORMAT_VERSION = 1

def get_machine_id() -> str:
    """Computes this computer's unique hardware-bound Machine ID."""
    components = []
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as key:
                guid, _ = winreg.QueryValueEx(key, "MachineGuid")
                components.append(str(guid).strip())
        except Exception:
            pass
        try:
            import subprocess
            cmd = 'powershell -NoProfile -Command "(Get-CimInstance -ClassName Win32_ComputerSystemProduct).UUID"'
            out = subprocess.check_output(cmd, shell=True, timeout=3, stderr=subprocess.DEVNULL).decode().strip()
            if out and len(out) > 5 and "Get-CimInstance" not in out:
                components.append(out)
        except Exception:
            pass
    try:
        components.append(str(uuid.getnode()))
    except Exception:
        pass
    if not components:
        components.append(os.environ.get("COMPUTERNAME", "UNKNOWN_PC"))
        
    raw = "::".join(components)
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest().upper()
    return f"MCH-{digest[0:4]}-{digest[4:8]}-{digest[8:12]}-{digest[12:16]}"

class OfflineLicenseClient:
    """
    Offline Client Verifier.
    Embed your Admin Public Key HEX into your application.
    """
    def __init__(self, public_key_hex: str, product_code: str, storage_file: Optional[str] = None):
        self.public_key_hex = public_key_hex.strip()
        self.product_code = product_code.strip().upper()
        self.storage_file = storage_file or os.path.join(os.getcwd(), f"{self.product_code.lower()}_license.dat")
        self.cached_status = None

    def verify_key(self, activation_key: str, machine_id: Optional[str] = None) -> Tuple[bool, str, Dict[str, Any]]:
        """Verifies activation key against the PC's Machine ID offline."""
        if ed25519 is None:
            return False, "Python 'cryptography' library is required. Run 'pip install cryptography'.", {}

        mid = (machine_id or get_machine_id()).strip().upper()
        key_raw = activation_key.strip()
        
        if not key_raw:
            return False, "Activation Key is empty.", {}

        try:
            pub_bytes = bytes.fromhex(self.public_key_hex)
            pub_key = ed25519.Ed25519PublicKey.from_public_bytes(pub_bytes)
        except Exception as e:
            return False, f"Invalid embedded public key: {e}", {}

        # Strip product prefix if present
        tokens = key_raw.split("-")
        if len(tokens) > 2 and len(tokens[0]) <= 8:
            payload_b32 = "".join(tokens[1:])
        else:
            payload_b32 = "".join(tokens)

        # Base32 pad
        pad_len = (8 - len(payload_b32) % 8) % 8
        payload_b32 += ("=" * pad_len)

        try:
            decoded = base64.b32decode(payload_b32, casefold=True)
        except Exception:
            return False, "Invalid activation key format.", {}

        if len(decoded) < 72:
            return False, "Key data is corrupt or incomplete.", {}

        try:
            magic, ver, expiry_ts, p_len = struct.unpack_from(">2sBIB", decoded, 0)
            if magic != KEY_MAGIC or ver != FORMAT_VERSION:
                return False, "Incompatible license key format.", {}

            offset = 8
            key_prod = decoded[offset:offset + p_len].decode("utf-8")
            offset += p_len

            c_len = decoded[offset]
            offset += 1
            key_cust = decoded[offset:offset + c_len].decode("utf-8")
            offset += c_len

            sig = decoded[offset:offset + 64]
        except Exception as e:
            return False, f"License parsing error: {e}", {}

        # Verify Product match
        if self.product_code and key_prod.upper() != self.product_code:
            return False, f"This key is for '{key_prod}', but this software is '{self.product_code}'.", {}

        # Reconstruct canonical payload with local Machine ID
        canonical = f"V1|{key_prod}|{mid}|{expiry_ts}|{key_cust}".encode("utf-8")

        # Cryptographic Verification
        try:
            pub_key.verify(sig, canonical)
        except InvalidSignature:
            return False, "ACTIVATION FAILED: This key is not valid for this computer's Machine ID.", {}
        except Exception as e:
            return False, f"Verification error: {e}", {}

        # Check Expiry
        now_ts = int(time.time())
        is_lifetime = (expiry_ts == 0)
        from datetime import datetime, timezone
        if is_lifetime:
            exp_str = "Lifetime License"
            days = 99999
        else:
            exp_dt = datetime.fromtimestamp(expiry_ts, tz=timezone.utc)
            exp_str = exp_dt.strftime("%Y-%m-%d")
            days = (expiry_ts - now_ts) // 86400
            if now_ts > expiry_ts:
                return False, f"License has EXPIRED on {exp_str}.", {
                    "product": key_prod, "customer": key_cust, "expiry": exp_str, "machine_id": mid
                }

        info = {
            "product": key_prod,
            "customer": key_cust,
            "expiry": exp_str,
            "is_lifetime": is_lifetime,
            "days_remaining": days,
            "machine_id": mid
        }
        return True, f"ACTIVATED: {key_prod} ({exp_str})", info

    def activate_and_save(self, activation_key: str) -> Tuple[bool, str, Dict[str, Any]]:
        """Verifies the key and if valid, saves it permanently on disk."""
        ok, msg, info = self.verify_key(activation_key)
        if ok:
            try:
                with open(self.storage_file, "w", encoding="utf-8") as f:
                    f.write(activation_key.strip())
            except Exception as e:
                return False, f"Key is valid but failed to save file: {e}", info
        return ok, msg, info

    def is_activated(self) -> Tuple[bool, str, Dict[str, Any]]:
        """Checks if a previously saved activation key exists and is currently valid."""
        if not os.path.exists(self.storage_file):
            return False, "Software is not activated.", {}
        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                saved_key = f.read().strip()
            return self.verify_key(saved_key)
        except Exception as e:
            return False, f"Failed to read license file: {e}", {}

    def deactivate(self):
        """Removes local license file."""
        if os.path.exists(self.storage_file):
            os.remove(self.storage_file)

