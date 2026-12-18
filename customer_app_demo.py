"""
Customer Application Demo - Billing Software v3.0
Demonstrates the exact customer experience:
1. PC automatically generates its hardware Machine ID.
2. Customer copies Machine ID and sends to admin.
3. Customer receives and enters Activation Key.
4. Software verifies 100% offline with Ed25519 Public Key.
5. Software activates permanently and saves license locally.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

# Add workspace to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from customer_sdk.license_verifier import OfflineLicenseClient, get_machine_id
from core.crypto import CryptoEngine

class CustomerAppDemo:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Customer Software - Billing Software v3.0 (Demo)")
        self.root.geometry("640x660")
        self.root.resizable(False, False)
        self.root.configure(bg="#0F172A")

        # Load embedded public key
        # In production, this 64-char hex string is hardcoded in customer software
        crypto_engine = CryptoEngine()
        self.public_key_hex = crypto_engine.get_public_key_hex()
        
        self.license_file = os.path.join(BASE_DIR, "data", "demo_customer_license.dat")
        self.client = OfflineLicenseClient(
            public_key_hex=self.public_key_hex,
            product_code="BILL",
            storage_file=self.license_file
        )
        
        self.machine_id = get_machine_id()
        self._build_ui()
        self._check_initial_license()

    def _build_ui(self):
        # Header Frame
        header = tk.Frame(self.root, bg="#1E293B", pady=16, padx=20)
        header.pack(fill="x")
        
        title = tk.Label(
            header,
            text="BILLING SOFTWARE v3.0",
            font=("Segoe UI", 16, "bold"),
            fg="#F8FAFC",
            bg="#1E293B"
        )
        title.pack(anchor="w")
        
        sub = tk.Label(
            header,
            text="Customer Edition - Offline Ed25519 Cryptographic Verification",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#1E293B"
        )
        sub.pack(anchor="w")

        # Status Banner
        self.status_banner = tk.Frame(self.root, bg="#EF4444", pady=10)
        self.status_banner.pack(fill="x")
        
        self.status_label = tk.Label(
            self.status_banner,
            text="STATUS: UNLICENSED / NOT ACTIVATED",
            font=("Segoe UI", 11, "bold"),
            fg="#FFFFFF",
            bg="#EF4444"
        )
        self.status_label.pack()

        # Main Container
        main = tk.Frame(self.root, bg="#0F172A", padx=24, pady=16)
        main.pack(fill="both", expand=True)

        # Step 1 Card: Customer Machine ID
        card1 = tk.LabelFrame(
            main,
            text=" Step 1: Your Machine ID (Send this to Admin) ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=16,
            pady=12,
            bd=1,
            relief="solid"
        )
        card1.pack(fill="x", pady=(0, 14))

        mid_box = tk.Frame(card1, bg="#1E293B")
        mid_box.pack(fill="x", pady=4)

        self.mid_entry = tk.Entry(
            mid_box,
            font=("Consolas", 13, "bold"),
            fg="#F1F5F9",
            bg="#0F172A",
            relief="flat",
            bd=6,
            justify="center"
        )
        self.mid_entry.insert(0, self.machine_id)
        self.mid_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        btn_copy_mid = tk.Button(
            mid_box,
            text="Copy ID",
            command=self._copy_machine_id,
            font=("Segoe UI", 9, "bold"),
            bg="#38BDF8",
            fg="#0F172A",
            activebackground="#0284C7",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2"
        )
        btn_copy_mid.pack(side="left", padx=(0, 4))

        btn_reset_mid = tk.Button(
            mid_box,
            text="My PC ID",
            command=self._reset_to_my_pc_id,
            font=("Segoe UI", 9),
            bg="#334155",
            fg="#94A3B8",
            activebackground="#475569",
            relief="flat",
            padx=8,
            pady=4,
            cursor="hand2"
        )
        btn_reset_mid.pack(side="left")

        lbl_hint = tk.Label(
            card1,
            text="* Test with your own PC ID or type ANY client's Machine ID here to test activation.",
            font=("Segoe UI", 8),
            fg="#94A3B8",
            bg="#1E293B",
            wraplength=540,
            justify="left"
        )
        lbl_hint.pack(anchor="w", pady=(6, 0))

        # Step 2 Card: Enter Activation Key
        card2 = tk.LabelFrame(
            main,
            text=" Step 2: Enter Activation Key ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=16,
            pady=12,
            bd=1,
            relief="solid"
        )
        card2.pack(fill="x", pady=(0, 14))

        self.key_text = tk.Text(
            card2,
            height=3,
            font=("Consolas", 10),
            bg="#0F172A",
            fg="#38BDF8",
            insertbackground="#FFFFFF",
            relief="flat",
            bd=6,
            wrap="char"
        )
        self.key_text.pack(fill="x", pady=(0, 10))

        btn_bar = tk.Frame(card2, bg="#1E293B")
        btn_bar.pack(fill="x")

        btn_paste = tk.Button(
            btn_bar,
            text="Paste Clipboard",
            command=self._paste_clipboard,
            font=("Segoe UI", 9),
            bg="#334155",
            fg="#F8FAFC",
            activebackground="#475569",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2"
        )
        btn_paste.pack(side="left")

        self.btn_activate = tk.Button(
            btn_bar,
            text="VERIFY & ACTIVATE",
            command=self._do_activate,
            font=("Segoe UI", 10, "bold"),
            bg="#22C55E",
            fg="#FFFFFF",
            activebackground="#16A34A",
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2"
        )
        self.btn_activate.pack(side="right")

        # Step 3 Card: License Status & Details
        card3 = tk.LabelFrame(
            main,
            text=" License Details ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=16,
            pady=10,
            bd=1,
            relief="solid"
        )
        card3.pack(fill="both", expand=True)

        self.details_label = tk.Label(
            card3,
            text="Waiting for activation key...",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg="#1E293B",
            justify="left",
            anchor="nw"
        )
        self.details_label.pack(fill="both", expand=True)

        # Bottom Bar
        bottom = tk.Frame(self.root, bg="#0F172A", padx=24, pady=10)
        bottom.pack(fill="x", side="bottom")

        btn_reset = tk.Button(
            bottom,
            text="Deactivate / Reset Demo",
            command=self._do_reset,
            font=("Segoe UI", 8),
            bg="#334155",
            fg="#94A3B8",
            activebackground="#475569",
            relief="flat",
            padx=8,
            pady=3,
            cursor="hand2"
        )
        btn_reset.pack(side="left")

        lbl_badge = tk.Label(
            bottom,
            text="🔒 Verified 100% Offline (No Internet)",
            font=("Segoe UI", 9, "bold"),
            fg="#10B981",
            bg="#0F172A"
        )
        lbl_badge.pack(side="right")

    def _copy_machine_id(self):
        mid = self.mid_entry.get().strip()
        self.root.clipboard_clear()
        self.root.clipboard_append(mid)
        messagebox.showinfo("Copied", f"Machine ID copied to clipboard!\n\n{mid}")

    def _reset_to_my_pc_id(self):
        self.mid_entry.delete(0, tk.END)
        self.mid_entry.insert(0, self.machine_id)

    def _paste_clipboard(self):
        try:
            txt = self.root.clipboard_get().strip()
            self.key_text.delete("1.0", tk.END)
            self.key_text.insert(tk.END, txt)
        except Exception:
            pass

    def _check_initial_license(self):
        ok, msg, info = self.client.is_activated()
        self._update_display(ok, msg, info)

    def _do_activate(self):
        key = self.key_text.get("1.0", tk.END).strip()
        target_mid = self.mid_entry.get().strip().upper()
        
        if not target_mid:
            messagebox.showwarning("Missing Machine ID", "Please enter or paste the Machine ID.")
            return

        if not key:
            messagebox.showwarning("Empty Key", "Please paste or enter your Activation Key first.")
            return

        ok, msg, info = self.client.verify_key(key, machine_id=target_mid)
        self._update_display(ok, msg, info)

        if ok:
            # Save locally
            try:
                with open(self.license_file, "w", encoding="utf-8") as f:
                    f.write(key)
            except Exception:
                pass

            messagebox.showinfo(
                "Activation Successful!",
                f"✅ Software activated successfully!\n\n"
                f"Product: {info.get('product')}\n"
                f"Bound Machine ID: {target_mid}\n"
                f"Validity: {info.get('expiry')}\n\n"
                f"The license is verified 100% offline using Ed25519."
            )
        else:
            messagebox.showerror(
                "Activation Failed",
                f"❌ {msg}\n\n"
                f"Machine ID Tested: {target_mid}\n"
                f"Make sure you generated the key for this exact Machine ID."
            )

    def _do_reset(self):
        self.client.deactivate()
        self.key_text.delete("1.0", tk.END)
        self._update_display(False, "License removed. Software unlicensed.", {})
        messagebox.showinfo("Reset", "Demo license removed. Software is now unlicensed.")

    def _update_display(self, is_valid: bool, msg: str, info: dict):
        if is_valid:
            self.status_banner.config(bg="#16A34A")
            self.status_label.config(text="✅ ACTIVATED & LICENSED (OFFLINE VERIFIED)", bg="#16A34A")
            txt = (
                f"Product:          {info.get('product', 'BILL')}\n"
                f"Licensed To:      {info.get('customer') or 'Authorized Licensee'}\n"
                f"Bound Machine:    {info.get('machine_id', self.machine_id)}\n"
                f"License Expiry:   {info.get('expiry', 'Lifetime')}\n"
                f"Status:           {msg}\n"
                f"Cryptographic:    Ed25519 Curve25519 Asymmetric Verified"
            )
            self.details_label.config(text=txt, fg="#4ADE80")
        else:
            self.status_banner.config(bg="#EF4444")
            self.status_label.config(text="❌ NOT ACTIVATED / UNLICENSED", bg="#EF4444")
            txt = (
                f"Status:           {msg}\n\n"
                f"To activate this software:\n"
                f"1. Copy your Machine ID above: {self.machine_id}\n"
                f"2. Send it to the software administrator.\n"
                f"3. Paste the generated Activation Key and click VERIFY & ACTIVATE."
            )
            self.details_label.config(text=txt, fg="#CBD5E1")

def main():
    root = tk.Tk()
    app = CustomerAppDemo(root)
    root.mainloop()

if __name__ == "__main__":
    main()

