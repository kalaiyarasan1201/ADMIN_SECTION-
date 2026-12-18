"""
Asymmetric Cryptographic Licensing Engine (Ed25519)
Provides non-repudiable offline license generation and verification.
Private key is exclusively kept on the Admin machine.
Customer software only receives the public verification key.
"""

import os
import time
import struct
import base64
from typing import Tuple, Optional, Dict, Any
from datetime import datetime, timezone

from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature

# Magic identifier for activation keys: 'AK' (Activation Key)
KEY_MAGIC = b"AK"
FORMAT_VERSION = 1

class CryptoEngine:
    """Manages asymmetric signing (Admin) and verification (Customer)."""

    def __init__(self, keys_dir: Optional[str] = None):
        if keys_dir is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            keys_dir = os.path.join(base_dir, "keys")
        self.keys_dir = keys_dir
        os.makedirs(self.keys_dir, exist_ok=True)
        
        self.priv_path = os.path.join(self.keys_dir, "admin_private.pem")
        self.pub_hex_path = os.path.join(self.keys_dir, "public_key.hex")
        self.pub_pem_path = os.path.join(self.keys_dir, "public_key.pem")
        
        self.private_key: Optional[ed25519.Ed25519PrivateKey] = None
        self.public_key: Optional[ed25519.Ed25519PublicKey] = None
        self._load_or_create_keys()

    def _load_or_create_keys(self):
        """Loads persistent admin signing key or generates a new pair on first run."""
        if os.path.exists(self.priv_path):
            with open(self.priv_path, "rb") as f:
                self.private_key = serialization.load_pem_private_key(f.read(), password=None)
            self.public_key = self.private_key.public_key()
        else:
            # Generate fresh Ed25519 keypair
            self.private_key = ed25519.Ed25519PrivateKey.generate()
            self.public_key = self.private_key.public_key()
            
            # Save private key (Strict Admin only)
            pem_priv = self.private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            with open(self.priv_path, "wb") as f:
                f.write(pem_priv)

        # Always ensure public key files are present for easy customer export
        pem_pub = self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        with open(self.pub_pem_path, "wb") as f:
            f.write(pem_pub)
            
        raw_pub = self.public_key.public_bytes_raw()
        with open(self.pub_hex_path, "w", encoding="utf-8") as f:
            f.write(raw_pub.hex().upper())

    def get_public_key_hex(self) -> str:
        """Returns 32-byte Ed25519 public key as 64-character hex string."""
        return self.public_key.public_bytes_raw().hex().upper()

    def get_public_key_bytes(self) -> bytes:
        return self.public_key.public_bytes_raw()

    @staticmethod
    def normalize_machine_id(machine_id: str) -> str:
        """Sanitizes machine ID input (uppercase, trimmed)."""
        return machine_id.strip().upper()

    @staticmethod
    def _create_canonical_payload(product_code: str, machine_id: str, expiry_ts: int, customer_name: str) -> bytes:
        """Builds strict canonical byte payload to sign/verify."""
        product = product_code.strip().upper()
        mid = CryptoEngine.normalize_machine_id(machine_id)
        cust = customer_name.strip()
        return f"V1|{product}|{mid}|{expiry_ts}|{cust}".encode("utf-8")

    def generate_license_json(
        self,
        machine_id: str,
        customer_name: str = "Valued Customer",
        company_name: str = "Enterprise",
        product: str = "DTR Billing Software",
        expiry_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generates a signed .license.json matching LedgerPro Enterprise verification.
        """
        import json
        import random
        import string

        mid = self.normalize_machine_id(machine_id)
        hex_suffix = "".join(random.choices("0123456789ABCDEF", k=8))
        ym = datetime.now(timezone.utc).strftime("%Y%m")
        license_id = f"DTR-LIC-{ym}-{hex_suffix}"
        now_iso = datetime.now(timezone.utc).isoformat()

        payload = {
            "schema": 1,
            "license_id": license_id,
            "product": product,
            "customer_name": customer_name.strip() or "Valued Customer",
            "company_name": company_name.strip() or "Enterprise",
            "machine_id": mid,
            "license_type": "LIFETIME" if not expiry_date else "SUBSCRIPTION",
            "issued_at": now_iso,
            "expiry_date": expiry_date,
            "status": "ACTIVE"
        }

        # Deterministic canonical JSON matching Dart's canonicalJsonString
        canonical_str = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        sig = self.private_key.sign(canonical_str.encode("utf-8"))
        sig_b64 = base64.b64encode(sig).decode("ascii")

        return {
            "payload": payload,
            "signature": sig_b64,
            "signature_algorithm": "Ed25519"
        }

    def generate_activation_key(
        self,
        machine_id: str,
        product_code: str = "BILL",
        expiry_ts: int = 0,
        customer_name: str = ""
    ) -> str:
        """
        Generates a digitally signed activation key bound strictly to the given Machine ID.
        
        :param machine_id: Customer's Machine ID (e.g. MCH-82A7-X91K-P54D)
        :param product_code: Software code (e.g. BILL, INV, SCH, POS, etc.)
        :param expiry_ts: Unix epoch timestamp for license expiry (0 = Lifetime)
        :param customer_name: Optional customer / company name
        :return: Formatted Activation Key string e.g. BILL-XXXX-XXXX-...
        """
        if not self.private_key:
            raise RuntimeError("Private key is not loaded in Admin software!")

        mid = self.normalize_machine_id(machine_id)
        prod = product_code.strip().upper()
        cust = customer_name.strip()
        
        if not mid:
            raise ValueError("Machine ID cannot be empty.")
        if not prod:
            prod = "GEN"

        # 1. Canonical payload
        canonical = self._create_canonical_payload(prod, mid, expiry_ts, cust)
        
        # 2. Ed25519 Asymmetric Digital Signature (64 bytes)
        signature = self.private_key.sign(canonical)
        
        # 3. Compact binary serialization
        p_bytes = prod.encode("utf-8")
        c_bytes = cust.encode("utf-8")
        
        # Pack header: [2B Magic][1B Version][4B Expiry uint32][1B ProdLen][Prod bytes][1B CustLen][Cust bytes][64B Signature]
        fmt = f">2sBIB{len(p_bytes)}sB{len(c_bytes)}s64s"
        packed = struct.pack(
            fmt,
            KEY_MAGIC,
            FORMAT_VERSION,
            expiry_ts,
            len(p_bytes),
            p_bytes,
            len(c_bytes),
            c_bytes,
            signature
        )
        
        # 4. Base32 encode with padding stripped
        b32_str = base64.b32encode(packed).decode("ascii").rstrip("=")
        
        # 5. Format into clean 5-character blocks with product prefix
        block_size = 5
        blocks = [b32_str[i:i + block_size] for i in range(0, len(b32_str), block_size)]
        return f"{prod}-" + "-".join(blocks)

    @staticmethod
    def verify_activation_key(
        activation_key: str,
        current_machine_id: str,
        public_key_hex_or_bytes: Any,
        expected_product_code: Optional[str] = None
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Offline client verification of an Activation Key.
        Uses ONLY the Ed25519 Public Key.
        
        :return: (is_valid, status_message, info_dict)
        """
        empty_info = {
            "product_code": "",
            "machine_id": "",
            "customer_name": "",
            "expiry_date": "N/A",
            "is_lifetime": False,
            "days_remaining": 0
        }
        
        key_raw = activation_key.strip()
        if not key_raw:
            return False, "Activation Key is empty.", empty_info

        # Extract public key
        try:
            if isinstance(public_key_hex_or_bytes, str):
                pub_bytes = bytes.fromhex(public_key_hex_or_bytes.strip())
            else:
                pub_bytes = public_key_hex_or_bytes
            pub_key = ed25519.Ed25519PublicKey.from_public_bytes(pub_bytes)
        except Exception as e:
            return False, f"Invalid verification public key: {str(e)}", empty_info

        # Remove hyphens and whitespace
        tokens = key_raw.split("-")
        
        # Detect if prefix is present
        # Format is PRODUCT-XXXXX-XXXXX-...
        if len(tokens) > 2 and len(tokens[0]) <= 8:
            prefix_prod = tokens[0].upper()
            payload_b32 = "".join(tokens[1:])
        else:
            prefix_prod = ""
            payload_b32 = "".join(tokens)

        # Restore Base32 padding
        pad_len = (8 - len(payload_b32) % 8) % 8
        payload_b32_padded = payload_b32 + ("=" * pad_len)
        
        try:
            decoded = base64.b32decode(payload_b32_padded, casefold=True)
        except Exception:
            return False, "Invalid key format or corrupted characters.", empty_info

        if len(decoded) < 72:  # Min header + signature size
            return False, "Activation Key data is incomplete or truncated.", empty_info

        try:
            magic, ver, expiry_ts, p_len = struct.unpack_from(">2sBIB", decoded, 0)
            if magic != KEY_MAGIC:
                return False, "Invalid license format identifier.", empty_info
            if ver != FORMAT_VERSION:
                return False, f"Unsupported license format version ({ver}).", empty_info

            offset = 8
            if offset + p_len > len(decoded):
                return False, "Corrupted product header.", empty_info
            product_code = decoded[offset:offset + p_len].decode("utf-8")
            offset += p_len

            c_len = decoded[offset]
            offset += 1
            if offset + c_len + 64 > len(decoded):
                return False, "Corrupted customer header.", empty_info
            customer_name = decoded[offset:offset + c_len].decode("utf-8")
            offset += c_len

            signature = decoded[offset:offset + 64]
        except Exception as e:
            return False, f"License parsing error: {str(e)}", empty_info

        # Check product code match if expected
        if expected_product_code:
            if product_code.upper() != expected_product_code.strip().upper():
                return False, f"Key is for product '{product_code}', not for '{expected_product_code}'.", empty_info

        # Normalize client Machine ID
        norm_mid = CryptoEngine.normalize_machine_id(current_machine_id)
        
        # Build canonical payload using CLIENT machine ID
        canonical = CryptoEngine._create_canonical_payload(product_code, norm_mid, expiry_ts, customer_name)

        # Asymmetric Ed25519 signature verification
        try:
            pub_key.verify(signature, canonical)
        except InvalidSignature:
            return False, "Activation failed: Key does not match this PC's Machine ID.", empty_info
        except Exception as e:
            return False, f"Cryptographic verification error: {str(e)}", empty_info

        # Check Expiry
        now_ts = int(time.time())
        is_lifetime = (expiry_ts == 0)
        
        if is_lifetime:
            expiry_str = "Lifetime License"
            days_remaining = 99999
        else:
            exp_dt = datetime.fromtimestamp(expiry_ts, tz=timezone.utc)
            expiry_str = exp_dt.strftime("%Y-%m-%d")
            diff_sec = expiry_ts - now_ts
            days_remaining = diff_sec // 86400
            if now_ts > expiry_ts:
                info = {
                    "product_code": product_code,
                    "machine_id": norm_mid,
                    "customer_name": customer_name,
                    "expiry_date": expiry_str,
                    "is_lifetime": False,
                    "days_remaining": days_remaining
                }
                return False, f"License expired on {expiry_str}.", info

        info = {
            "product_code": product_code,
            "machine_id": norm_mid,
            "customer_name": customer_name,
            "expiry_date": expiry_str,
            "is_lifetime": is_lifetime,
            "days_remaining": days_remaining
        }
        
        status_msg = f"ACTIVATED: Valid {product_code} license ({expiry_str})"
        return True, status_msg, info


