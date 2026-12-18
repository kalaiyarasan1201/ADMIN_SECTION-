"""
ACTIVATION KEY GENERATOR - ADMIN SOFTWARE
Professional Windows Desktop License Management System
Asymmetric Ed25519 Cryptographic Signing
"""

import os
import sys
import time
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# Add current folder to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.crypto import CryptoEngine
from core.database import LicenseDatabase
from core.machine_id import get_machine_id

# Product options
PRODUCT_PRESETS = [
    ("Billing Software", "BILL"),
    ("Invoice Software", "INV"),
    ("School Software", "SCH"),
    ("POS Software", "POS"),
    ("Inventory Software", "INVNT"),
    ("Custom Product...", "CUSTOM")
]

EXPIRY_PRESETS = [
    ("Lifetime (No Expiry)", "0"),
    ("30 Days", "30"),
    ("90 Days", "90"),
    ("180 Days", "180"),
    ("1 Year (365 Days)", "365"),
    ("2 Years (730 Days)", "730"),
    ("Custom Date (YYYY-MM-DD)", "CUSTOM")
]

class ActivationKeyAdminApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Activation Key Generator - Admin Licensing Suite")
        self.root.geometry("820x760")
        self.root.minsize(760, 680)
        self.root.configure(bg="#0F172A")

        # Initialize Engines
        self.crypto = CryptoEngine()
        self.db = LicenseDatabase()
        
        # Style configuration
        self._setup_styles()
        self._build_ui()
        self._load_history()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configure Notebook
        style.configure("TNotebook", background="#0F172A", borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background="#1E293B",
            foreground="#94A3B8",
            padding=[16, 8],
            font=("Segoe UI", 10, "bold")
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#2563EB"), ("active", "#334155")],
            foreground=[("selected", "#FFFFFF"), ("active", "#F8FAFC")]
        )
        
        # Configure Treeview
        style.configure(
            "Treeview",
            background="#1E293B",
            foreground="#F8FAFC",
            fieldbackground="#1E293B",
            rowheight=26,
            font=("Segoe UI", 9)
        )
        style.configure(
            "Treeview.Heading",
            background="#334155",
            foreground="#F8FAFC",
            font=("Segoe UI", 9, "bold")
        )
        style.map(
            "Treeview",
            background=[("selected", "#2563EB")],
            foreground=[("selected", "#FFFFFF")]
        )

    def _build_ui(self):
        # Top Header Banner
        header = tk.Frame(self.root, bg="#1E293B", pady=14, padx=24)
        header.pack(fill="x")

        title_frame = tk.Frame(header, bg="#1E293B")
        title_frame.pack(fill="x")

        lbl_title = tk.Label(
            title_frame,
            text="ACTIVATION KEY GENERATOR",
            font=("Segoe UI", 18, "bold"),
            fg="#F8FAFC",
            bg="#1E293B"
        )
        lbl_title.pack(side="left")

        lbl_badge = tk.Label(
            title_frame,
            text="🔒 Ed25519 Asymmetric 256-bit Secure",
            font=("Segoe UI", 9, "bold"),
            fg="#10B981",
            bg="#064E3B",
            padx=10,
            pady=4,
            relief="flat"
        )
        lbl_badge.pack(side="right")

        lbl_subtitle = tk.Label(
            header,
            text="Cryptographically bind software licenses to customer Machine IDs with offline verification",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#1E293B"
        )
        lbl_subtitle.pack(anchor="w", pady=(2, 0))

        # Main Notebook (Tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=12)

        # Tab 1: Key Generator
        self.tab_generator = tk.Frame(self.notebook, bg="#0F172A", padx=16, pady=16)
        self.notebook.add(self.tab_generator, text=" ⚡ Generator ")

        # Tab 2: License History & Search
        self.tab_history = tk.Frame(self.notebook, bg="#0F172A", padx=16, pady=16)
        self.notebook.add(self.tab_history, text=" 📋 License History ")

        # Tab 3: Client Verifier & Simulator
        self.tab_verifier = tk.Frame(self.notebook, bg="#0F172A", padx=16, pady=16)
        self.notebook.add(self.tab_verifier, text=" 🔍 Test / Verify Key ")

        # Tab 4: Public Key & Software Integration Kit
        self.tab_integration = tk.Frame(self.notebook, bg="#0F172A", padx=16, pady=16)
        self.notebook.add(self.tab_integration, text=" 🛠️ Customer Integration Kit ")

        # Build individual tabs
        self._build_generator_tab()
        self._build_history_tab()
        self._build_verifier_tab()
        self._build_integration_tab()

    # -------------------------------------------------------------
    # TAB 1: GENERATOR TAB
    # -------------------------------------------------------------
    def _build_generator_tab(self):
        container = tk.Frame(self.tab_generator, bg="#0F172A")
        container.pack(fill="both", expand=True)

        # 1. Machine ID Section (Card)
        card_mid = tk.LabelFrame(
            container,
            text=" 1. Customer Machine ID (Required) ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=16,
            pady=12,
            bd=1,
            relief="solid"
        )
        card_mid.pack(fill="x", pady=(0, 12))

        mid_input_row = tk.Frame(card_mid, bg="#1E293B")
        mid_input_row.pack(fill="x", pady=4)

        self.mid_entry = tk.Entry(
            mid_input_row,
            font=("Consolas", 13, "bold"),
            bg="#0F172A",
            fg="#F1F5F9",
            insertbackground="#FFFFFF",
            relief="flat",
            bd=6
        )
        self.mid_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.mid_entry.insert(0, "MCH-82A7-X91K-P54D")

        btn_paste_mid = tk.Button(
            mid_input_row,
            text="Paste",
            command=self._paste_machine_id,
            font=("Segoe UI", 9, "bold"),
            bg="#334155",
            fg="#F8FAFC",
            activebackground="#475569",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2"
        )
        btn_paste_mid.pack(side="left", padx=(0, 6))

        btn_use_current = tk.Button(
            mid_input_row,
            text="This PC's ID",
            command=self._use_current_pc_id,
            font=("Segoe UI", 9),
            bg="#334155",
            fg="#94A3B8",
            activebackground="#475569",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2"
        )
        btn_use_current.pack(side="left")

        lbl_mid_note = tk.Label(
            card_mid,
            text="The key generated will ONLY unlock this specific computer.",
            font=("Segoe UI", 8),
            fg="#94A3B8",
            bg="#1E293B"
        )
        lbl_mid_note.pack(anchor="w", pady=(4, 0))

        # 2. Options Section (Product, Expiry, Customer)
        card_opt = tk.LabelFrame(
            container,
            text=" 2. Software & License Parameters ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=16,
            pady=10,
            bd=1,
            relief="solid"
        )
        card_opt.pack(fill="x", pady=(0, 12))

        # Row 1: Product Code & Expiry
        row1 = tk.Frame(card_opt, bg="#1E293B")
        row1.pack(fill="x", pady=4)

        # Product Selector
        lbl_prod = tk.Label(row1, text="Product:", font=("Segoe UI", 9, "bold"), fg="#CBD5E1", bg="#1E293B", width=12, anchor="w")
        lbl_prod.grid(row=0, column=0, sticky="w", pady=4)

        self.prod_var = tk.StringVar(value="Billing Software")
        self.prod_combo = ttk.Combobox(
            row1,
            textvariable=self.prod_var,
            values=[name for name, _ in PRODUCT_PRESETS],
            state="readonly",
            width=22,
            font=("Segoe UI", 9)
        )
        self.prod_combo.grid(row=0, column=1, sticky="w", padx=(0, 10))
        self.prod_combo.bind("<<ComboboxSelected>>", self._on_product_change)

        lbl_custom_prod = tk.Label(row1, text="Code:", font=("Segoe UI", 9), fg="#94A3B8", bg="#1E293B")
        lbl_custom_prod.grid(row=0, column=2, sticky="w", padx=(0, 4))

        self.custom_prod_entry = tk.Entry(
            row1,
            font=("Consolas", 10, "bold"),
            bg="#0F172A",
            fg="#38BDF8",
            insertbackground="#FFFFFF",
            relief="flat",
            bd=4,
            width=10
        )
        self.custom_prod_entry.insert(0, "BILL")
        self.custom_prod_entry.grid(row=0, column=3, sticky="w")

        # Expiry Selector
        lbl_exp = tk.Label(row1, text="License Expiry:", font=("Segoe UI", 9, "bold"), fg="#CBD5E1", bg="#1E293B", width=14, anchor="w")
        lbl_exp.grid(row=0, column=4, sticky="w", padx=(20, 0), pady=4)

        self.exp_var = tk.StringVar(value="Lifetime (No Expiry)")
        self.exp_combo = ttk.Combobox(
            row1,
            textvariable=self.exp_var,
            values=[name for name, _ in EXPIRY_PRESETS],
            state="readonly",
            width=22,
            font=("Segoe UI", 9)
        )
        self.exp_combo.grid(row=0, column=5, sticky="w")
        self.exp_combo.bind("<<ComboboxSelected>>", self._on_expiry_change)

        # Row 2: Customer Name & Notes
        row2 = tk.Frame(card_opt, bg="#1E293B")
        row2.pack(fill="x", pady=(6, 4))

        lbl_cust = tk.Label(row2, text="Customer Name:", font=("Segoe UI", 9, "bold"), fg="#CBD5E1", bg="#1E293B", width=12, anchor="w")
        lbl_cust.grid(row=0, column=0, sticky="w", pady=4)

        self.cust_entry = tk.Entry(
            row2,
            font=("Segoe UI", 10),
            bg="#0F172A",
            fg="#F1F5F9",
            insertbackground="#FFFFFF",
            relief="flat",
            bd=4,
            width=30
        )
        self.cust_entry.insert(0, "Acme Retail Store")
        self.cust_entry.grid(row=0, column=1, sticky="w", padx=(0, 20))

        lbl_notes = tk.Label(row2, text="Internal Note:", font=("Segoe UI", 9), fg="#94A3B8", bg="#1E293B")
        lbl_notes.grid(row=0, column=2, sticky="w", padx=(0, 6))

        self.notes_entry = tk.Entry(
            row2,
            font=("Segoe UI", 9),
            bg="#0F172A",
            fg="#94A3B8",
            insertbackground="#FFFFFF",
            relief="flat",
            bd=4,
            width=32
        )
        self.notes_entry.grid(row=0, column=3, sticky="w")

        # 3. Action Buttons (Big Generate Key)
        action_bar = tk.Frame(container, bg="#0F172A", pady=6)
        action_bar.pack(fill="x")

        self.btn_generate = tk.Button(
            action_bar,
            text="⚡  GENERATE ACTIVATION KEY",
            command=self._generate_key,
            font=("Segoe UI", 12, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=24,
            pady=8,
            cursor="hand2"
        )
        self.btn_generate.pack(side="left", padx=(0, 10))

        btn_clear = tk.Button(
            action_bar,
            text="Clear",
            command=self._clear_generator_fields,
            font=("Segoe UI", 10),
            bg="#334155",
            fg="#94A3B8",
            activebackground="#475569",
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2"
        )
        btn_clear.pack(side="left")

        # 4. Result Section (Activation Key Output Card)
        card_res = tk.LabelFrame(
            container,
            text=" 3. Generated Activation Key (Send to Customer) ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=16,
            pady=12,
            bd=1,
            relief="solid"
        )
        card_res.pack(fill="both", expand=True, pady=(10, 0))

        self.key_output = tk.Text(
            card_res,
            height=4,
            font=("Consolas", 11, "bold"),
            bg="#0F172A",
            fg="#38BDF8",
            insertbackground="#FFFFFF",
            relief="flat",
            bd=6,
            wrap="char"
        )
        self.key_output.pack(fill="x", pady=(0, 10))

        output_btn_row = tk.Frame(card_res, bg="#1E293B")
        output_btn_row.pack(fill="x")

        self.btn_copy = tk.Button(
            output_btn_row,
            text="📋  COPY ACTIVATION KEY",
            command=self._copy_activation_key,
            font=("Segoe UI", 11, "bold"),
            bg="#16A34A",
            fg="#FFFFFF",
            activebackground="#15803D",
            relief="flat",
            padx=18,
            pady=6,
            cursor="hand2"
        )
        self.btn_copy.pack(side="left", padx=(0, 10))

        btn_copy_json = tk.Button(
            output_btn_row,
            text="📄  Copy .license.json",
            command=self._copy_license_json,
            font=("Segoe UI", 9, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        )
        btn_copy_json.pack(side="left", padx=(0, 10))

        btn_save_lic = tk.Button(
            output_btn_row,
            text="💾  Save .license.json File",
            command=self._save_license_json_file,
            font=("Segoe UI", 9),
            bg="#334155",
            fg="#F8FAFC",
            activebackground="#475569",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2"
        )
        btn_save_lic.pack(side="left")

        self.lbl_copy_toast = tk.Label(
            output_btn_row,
            text="",
            font=("Segoe UI", 10, "bold"),
            fg="#22C55E",
            bg="#1E293B"
        )
        self.lbl_copy_toast.pack(side="left", padx=16)

    # -------------------------------------------------------------
    # TAB 2: LICENSE HISTORY & SEARCH
    # -------------------------------------------------------------
    def _build_history_tab(self):
        container = tk.Frame(self.tab_history, bg="#0F172A")
        container.pack(fill="both", expand=True)

        # Search / Filter Bar
        search_bar = tk.Frame(container, bg="#1E293B", padx=14, pady=10)
        search_bar.pack(fill="x", pady=(0, 10))

        lbl_search = tk.Label(
            search_bar,
            text="Search:",
            font=("Segoe UI", 10, "bold"),
            fg="#F8FAFC",
            bg="#1E293B"
        )
        lbl_search.pack(side="left", padx=(0, 8))

        self.search_entry = tk.Entry(
            search_bar,
            font=("Segoe UI", 10),
            bg="#0F172A",
            fg="#F1F5F9",
            insertbackground="#FFFFFF",
            relief="flat",
            bd=5,
            width=36
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self._on_search_query())

        btn_search = tk.Button(
            search_bar,
            text="Search",
            command=self._on_search_query,
            font=("Segoe UI", 9, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2"
        )
        btn_search.pack(side="left", padx=(0, 8))

        btn_refresh = tk.Button(
            search_bar,
            text="Refresh All",
            command=self._load_history,
            font=("Segoe UI", 9),
            bg="#334155",
            fg="#CBD5E1",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        )
        btn_refresh.pack(side="left", padx=(0, 8))

        btn_export = tk.Button(
            search_bar,
            text="Export CSV",
            command=self._export_history_csv,
            font=("Segoe UI", 9),
            bg="#334155",
            fg="#CBD5E1",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        )
        btn_export.pack(side="right")

        # Treeview for records
        tree_frame = tk.Frame(container, bg="#1E293B")
        tree_frame.pack(fill="both", expand=True)

        columns = ("id", "machine_id", "product", "customer", "expiry", "created_at")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        
        self.tree.heading("id", text="ID")
        self.tree.heading("machine_id", text="Machine ID")
        self.tree.heading("product", text="Product")
        self.tree.heading("customer", text="Customer")
        self.tree.heading("expiry", text="Expiry")
        self.tree.heading("created_at", text="Generated On")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("machine_id", width=180, anchor="w")
        self.tree.column("product", width=80, anchor="center")
        self.tree.column("customer", width=160, anchor="w")
        self.tree.column("expiry", width=110, anchor="center")
        self.tree.column("created_at", width=140, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.bind("<<TreeviewSelect>>", self._on_history_select)

        # Selected Record Detail / Actions Bar
        detail_frame = tk.LabelFrame(
            container,
            text=" Selected Record Details ",
            font=("Segoe UI", 9, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=12,
            pady=10
        )
        detail_frame.pack(fill="x", pady=(10, 0))

        self.selected_key_preview = tk.Entry(
            detail_frame,
            font=("Consolas", 10),
            bg="#0F172A",
            fg="#38BDF8",
            relief="flat",
            bd=4
        )
        self.selected_key_preview.pack(fill="x", pady=(0, 8))

        btn_row = tk.Frame(detail_frame, bg="#1E293B")
        btn_row.pack(fill="x")

        btn_copy_sel = tk.Button(
            btn_row,
            text="Copy Key",
            command=self._copy_selected_key,
            font=("Segoe UI", 9, "bold"),
            bg="#16A34A",
            fg="#FFFFFF",
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2"
        )
        btn_copy_sel.pack(side="left", padx=(0, 8))

        btn_load_generator = tk.Button(
            btn_row,
            text="Load into Generator",
            command=self._load_selected_into_generator,
            font=("Segoe UI", 9),
            bg="#334155",
            fg="#F8FAFC",
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2"
        )
        btn_load_generator.pack(side="left", padx=(0, 8))

        btn_delete = tk.Button(
            btn_row,
            text="Delete Record",
            command=self._delete_selected_record,
            font=("Segoe UI", 9),
            bg="#991B1B",
            fg="#FFFFFF",
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2"
        )
        btn_delete.pack(side="right")

    # -------------------------------------------------------------
    # TAB 3: CLIENT VERIFIER & TEST TOOL
    # -------------------------------------------------------------
    def _build_verifier_tab(self):
        container = tk.Frame(self.tab_verifier, bg="#0F172A")
        container.pack(fill="both", expand=True)

        card = tk.LabelFrame(
            container,
            text=" Offline License Verification Tester (Simulate Customer PC) ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=16,
            pady=14,
            bd=1,
            relief="solid"
        )
        card.pack(fill="both", expand=True)

        lbl_desc = tk.Label(
            card,
            text="Test whether an Activation Key matches a specific Machine ID offline using ONLY the Public Key.\n"
                 "This performs the exact same mathematical verification run on the customer's computer.",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#1E293B",
            justify="left"
        )
        lbl_desc.pack(anchor="w", pady=(0, 12))

        # Test Machine ID input
        lbl_t_mid = tk.Label(card, text="Test Machine ID:", font=("Segoe UI", 9, "bold"), fg="#CBD5E1", bg="#1E293B")
        lbl_t_mid.pack(anchor="w")

        self.test_mid_entry = tk.Entry(
            card,
            font=("Consolas", 11),
            bg="#0F172A",
            fg="#F1F5F9",
            relief="flat",
            bd=5
        )
        self.test_mid_entry.pack(fill="x", pady=(2, 10))
        self.test_mid_entry.insert(0, "MCH-82A7-X91K-P54D")

        # Test Activation Key input
        lbl_t_key = tk.Label(card, text="Activation Key to Test:", font=("Segoe UI", 9, "bold"), fg="#CBD5E1", bg="#1E293B")
        lbl_t_key.pack(anchor="w")

        self.test_key_text = tk.Text(
            card,
            height=3,
            font=("Consolas", 10),
            bg="#0F172A",
            fg="#38BDF8",
            relief="flat",
            bd=5
        )
        self.test_key_text.pack(fill="x", pady=(2, 10))

        btn_row = tk.Frame(card, bg="#1E293B")
        btn_row.pack(fill="x", pady=(0, 10))

        btn_test = tk.Button(
            btn_row,
            text="🔍  VERIFY KEY OFFLINE",
            command=self._do_test_verification,
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2"
        )
        btn_test.pack(side="left", padx=(0, 10))

        btn_paste_test = tk.Button(
            btn_row,
            text="Paste Generated Key",
            command=self._paste_generated_into_test,
            font=("Segoe UI", 9),
            bg="#334155",
            fg="#CBD5E1",
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2"
        )
        btn_paste_test.pack(side="left")

        # Verification Result Box
        self.test_result_box = tk.Label(
            card,
            text="Enter Machine ID and Activation Key above, then click VERIFY.",
            font=("Segoe UI", 10),
            fg="#CBD5E1",
            bg="#0F172A",
            relief="flat",
            padx=12,
            pady=12,
            justify="left",
            anchor="nw"
        )
        self.test_result_box.pack(fill="both", expand=True)

    # -------------------------------------------------------------
    # TAB 4: CUSTOMER INTEGRATION KIT & PUBLIC KEY
    # -------------------------------------------------------------
    def _build_integration_tab(self):
        container = tk.Frame(self.tab_integration, bg="#0F172A")
        container.pack(fill="both", expand=True)

        # Public Key Card
        card_pub = tk.LabelFrame(
            container,
            text=" Ed25519 Public Verification Key (Embed in Customer Software) ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=14,
            pady=10,
            bd=1,
            relief="solid"
        )
        card_pub.pack(fill="x", pady=(0, 12))

        pub_hex = self.crypto.get_public_key_hex()

        lbl_hex = tk.Label(card_pub, text="Public Key (32-byte Hex):", font=("Segoe UI", 9, "bold"), fg="#CBD5E1", bg="#1E293B")
        lbl_hex.pack(anchor="w")

        pub_row = tk.Frame(card_pub, bg="#1E293B")
        pub_row.pack(fill="x", pady=4)

        entry_pub = tk.Entry(
            pub_row,
            font=("Consolas", 10),
            bg="#0F172A",
            fg="#10B981",
            relief="flat",
            bd=5
        )
        entry_pub.insert(0, pub_hex)
        entry_pub.config(state="readonly")
        entry_pub.pack(side="left", fill="x", expand=True, padx=(0, 8))

        btn_copy_pub = tk.Button(
            pub_row,
            text="Copy Hex",
            command=lambda: self._copy_to_clip(pub_hex, "Public key hex copied!"),
            font=("Segoe UI", 9, "bold"),
            bg="#334155",
            fg="#F8FAFC",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        )
        btn_copy_pub.pack(side="right")

        # Code Snippets Card
        card_code = tk.LabelFrame(
            container,
            text=" Integration Snippets for Windows Software ",
            font=("Segoe UI", 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=14,
            pady=10,
            bd=1,
            relief="solid"
        )
        card_code.pack(fill="both", expand=True)

        lbl_instructions = tk.Label(
            card_code,
            text="Never put your admin_private.pem key in customer software! Only distribute the public key above.",
            font=("Segoe UI", 9, "bold"),
            fg="#F59E0B",
            bg="#1E293B"
        )
        lbl_instructions.pack(anchor="w", pady=(0, 8))

        # Snippet Text Box
        self.code_text = tk.Text(
            card_code,
            font=("Consolas", 9),
            bg="#0F172A",
            fg="#E2E8F0",
            relief="flat",
            bd=6,
            wrap="none"
        )
        self.code_text.pack(fill="both", expand=True, pady=(0, 8))

        snippet_content = f"""# ========================================================
# PYTHON INTEGRATION (Billing, POS, School Software)
# ========================================================
from customer_sdk.license_verifier import OfflineLicenseClient, get_machine_id

PUBLIC_KEY_HEX = "{pub_hex}"
PRODUCT_CODE = "BILL"  # Match your software product code

client = OfflineLicenseClient(PUBLIC_KEY_HEX, PRODUCT_CODE)

# 1. Show PC's Machine ID to customer:
machine_id = get_machine_id()
print("Send this Machine ID to admin:", machine_id)

# 2. When customer pastes their activation key:
is_valid, msg, info = client.activate_and_save(activation_key)
if is_valid:
    print("Software activated offline successfully!")
else:
    print("Activation failed:", msg)

# 3. On every app startup (offline check):
is_valid, msg, info = client.is_activated()
if not is_valid:
    show_activation_dialog()
"""
        self.code_text.insert(tk.END, snippet_content)
        self.code_text.config(state="disabled")

    # -------------------------------------------------------------
    # EVENT HANDLERS & BUSINESS LOGIC
    # -------------------------------------------------------------
    def _paste_machine_id(self):
        try:
            val = self.root.clipboard_get().strip()
            self.mid_entry.delete(0, tk.END)
            self.mid_entry.insert(0, val)
        except Exception:
            pass

    def _use_current_pc_id(self):
        cur_id = get_machine_id()
        self.mid_entry.delete(0, tk.END)
        self.mid_entry.insert(0, cur_id)

    def _on_product_change(self, event=None):
        selected_name = self.prod_var.get()
        for name, code in PRODUCT_PRESETS:
            if name == selected_name:
                if code != "CUSTOM":
                    self.custom_prod_entry.delete(0, tk.END)
                    self.custom_prod_entry.insert(0, code)
                else:
                    self.custom_prod_entry.delete(0, tk.END)
                    self.custom_prod_entry.focus()
                break

    def _on_expiry_change(self, event=None):
        pass

    def _calculate_expiry_ts(self) -> tuple[int, str]:
        selected_name = self.exp_var.get()
        days_val = "0"
        for name, val in EXPIRY_PRESETS:
            if name == selected_name:
                days_val = val
                break

        if days_val == "0":
            return 0, "Lifetime"
        elif days_val.isdigit():
            days = int(days_val)
            exp_date = datetime.now() + timedelta(days=days)
            exp_ts = int(exp_date.timestamp())
            return exp_ts, exp_date.strftime("%Y-%m-%d")
        else:
            # Custom date prompt if needed
            return 0, "Lifetime"

    def _generate_key(self):
        machine_id = self.mid_entry.get().strip().upper()
        if not machine_id:
            messagebox.showwarning("Missing Machine ID", "Please enter or paste the customer's Machine ID.")
            self.mid_entry.focus()
            return

        product_code = self.custom_prod_entry.get().strip().upper()
        if not product_code:
            product_code = "BILL"

        customer_name = self.cust_entry.get().strip()
        notes = self.notes_entry.get().strip()
        expiry_ts, expiry_str = self._calculate_expiry_ts()

        try:
            # Cryptographic Generation
            key = self.crypto.generate_activation_key(
                machine_id=machine_id,
                product_code=product_code,
                expiry_ts=expiry_ts,
                customer_name=customer_name
            )

            # Display
            self.key_output.delete("1.0", tk.END)
            self.key_output.insert(tk.END, key)

            # Save in SQLite History
            self.db.save_license(
                machine_id=machine_id,
                product_code=product_code,
                activation_key=key,
                expiry_ts=expiry_ts,
                expiry_date_str=expiry_str,
                customer_name=customer_name,
                notes=notes
            )

            # Auto-copy to clipboard for frictionless UX
            self.root.clipboard_clear()
            self.root.clipboard_append(key)
            self._show_toast("✓ Key Generated & Copied to Clipboard!")

            # Refresh history
            self._load_history()

        except Exception as e:
            messagebox.showerror("Key Generation Error", f"Failed to generate key: {str(e)}")

    def _copy_activation_key(self):
        key = self.key_output.get("1.0", tk.END).strip()
        if not key:
            messagebox.showinfo("Empty", "No key has been generated yet.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(key)
        self._show_toast("✓ Copied to Clipboard!")

    def _show_toast(self, text: str):
        self.lbl_copy_toast.config(text=text)
        self.root.after(3500, lambda: self.lbl_copy_toast.config(text=""))

    def _copy_to_clip(self, text: str, msg: str):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Copied", msg)

    def _clear_generator_fields(self):
        self.mid_entry.delete(0, tk.END)
        self.key_output.delete("1.0", tk.END)
        self.cust_entry.delete(0, tk.END)
        self.notes_entry.delete(0, tk.END)
        self.lbl_copy_toast.config(text="")
        self.mid_entry.focus()

    def _copy_license_json(self):
        mid = self.mid_entry.get().strip().upper()
        if not mid:
            messagebox.showwarning("Missing Machine ID", "Please enter customer Machine ID first.")
            return
        cust = self.cust_entry.get().strip() or "Valued Customer"
        prod = self.prod_var.get() or "DTR Billing Software"
        
        try:
            import json
            lic_data = self.crypto.generate_license_json(
                machine_id=mid,
                customer_name=cust,
                product=prod
            )
            json_str = json.dumps(lic_data, indent=2)
            self.root.clipboard_clear()
            self.root.clipboard_append(json_str)
            self._show_toast("✓ .license.json Copied to Clipboard!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate JSON: {e}")

    def _save_license_json_file(self):
        mid = self.mid_entry.get().strip().upper()
        if not mid:
            messagebox.showwarning("Missing Machine ID", "Please enter customer Machine ID first.")
            return
        cust = self.cust_entry.get().strip() or "Valued Customer"
        prod = self.prod_var.get() or "DTR Billing Software"
        
        try:
            import json
            lic_data = self.crypto.generate_license_json(
                machine_id=mid,
                customer_name=cust,
                product=prod
            )
            lic_id = lic_data["payload"]["license_id"]
            filename = f"{lic_id}.license.json"
            
            filepath = filedialog.asksaveasfilename(
                defaultextension=".license.json",
                filetypes=[("License JSON", "*.license.json"), ("All Files", "*.*")],
                initialfile=filename
            )
            if filepath:
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(lic_data, f, indent=2)
                messagebox.showinfo("Saved", f"License file saved:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save JSON: {e}")

    def _save_license_file(self):
        key = self.key_output.get("1.0", tk.END).strip()
        if not key:
            messagebox.showwarning("Empty", "Generate an activation key first.")
            return
        mid = self.mid_entry.get().strip().upper()
        prod = self.custom_prod_entry.get().strip().upper()
        filename = f"{prod}_{mid}.lic".replace(":", "_").replace("/", "_")
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".lic",
            filetypes=[("License File", "*.lic"), ("All Files", "*.*")],
            initialfile=filename
        )
        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(key)
            messagebox.showinfo("Saved", f"License file saved successfully:\n{filepath}")

    # History Functions
    def _load_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        records = self.db.get_all(limit=300)
        for r in records:
            self.tree.insert(
                "",
                "end",
                iid=str(r["id"]),
                values=(
                    r["id"],
                    r["machine_id"],
                    r["product_code"],
                    r["customer_name"] or "-",
                    r["expiry_date_str"] or "Lifetime",
                    r["created_at"]
                )
            )

    def _on_search_query(self):
        q = self.search_entry.get().strip()
        for item in self.tree.get_children():
            self.tree.delete(item)
        if not q:
            records = self.db.get_all()
        else:
            records = self.db.search(q)
        for r in records:
            self.tree.insert(
                "",
                "end",
                iid=str(r["id"]),
                values=(
                    r["id"],
                    r["machine_id"],
                    r["product_code"],
                    r["customer_name"] or "-",
                    r["expiry_date_str"] or "Lifetime",
                    r["created_at"]
                )
            )

    def _on_history_select(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
        rec_id = int(selected[0])
        r = self.db.get_by_id(rec_id)
        if r:
            self.selected_key_preview.delete(0, tk.END)
            self.selected_key_preview.insert(0, r["activation_key"])

    def _copy_selected_key(self):
        key = self.selected_key_preview.get().strip()
        if not key:
            messagebox.showinfo("Select Record", "Please select a record from the list first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(key)
        messagebox.showinfo("Copied", "Activation key copied to clipboard!")

    def _load_selected_into_generator(self):
        selected = self.tree.selection()
        if not selected:
            return
        rec_id = int(selected[0])
        r = self.db.get_by_id(rec_id)
        if r:
            self.mid_entry.delete(0, tk.END)
            self.mid_entry.insert(0, r["machine_id"])
            self.custom_prod_entry.delete(0, tk.END)
            self.custom_prod_entry.insert(0, r["product_code"])
            self.cust_entry.delete(0, tk.END)
            self.cust_entry.insert(0, r["customer_name"] or "")
            self.key_output.delete("1.0", tk.END)
            self.key_output.insert(tk.END, r["activation_key"])
            self.notebook.select(self.tab_generator)

    def _delete_selected_record(self):
        selected = self.tree.selection()
        if not selected:
            return
        rec_id = int(selected[0])
        if messagebox.askyesno("Confirm Delete", f"Delete record #{rec_id} from database history?"):
            self.db.delete(rec_id)
            self.selected_key_preview.delete(0, tk.END)
            self._load_history()

    def _export_history_csv(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Spreadsheet", "*.csv")],
            initialfile="licenses_export.csv"
        )
        if filepath:
            count = self.db.export_csv(filepath)
            messagebox.showinfo("Export Complete", f"Successfully exported {count} license records to:\n{filepath}")

    # Verifier Tab Handlers
    def _paste_generated_into_test(self):
        gen_key = self.key_output.get("1.0", tk.END).strip()
        mid = self.mid_entry.get().strip()
        if gen_key:
            self.test_key_text.delete("1.0", tk.END)
            self.test_key_text.insert(tk.END, gen_key)
        if mid:
            self.test_mid_entry.delete(0, tk.END)
            self.test_mid_entry.insert(0, mid)

    def _do_test_verification(self):
        mid = self.test_mid_entry.get().strip().upper()
        key = self.test_key_text.get("1.0", tk.END).strip()
        pub_hex = self.crypto.get_public_key_hex()

        if not mid or not key:
            messagebox.showwarning("Input Required", "Please provide both Machine ID and Activation Key.")
            return

        ok, msg, info = CryptoEngine.verify_activation_key(key, mid, pub_hex)
        if ok:
            txt = (
                f"✅ VERIFICATION SUCCESSFUL\n\n"
                f"Status:           {msg}\n"
                f"Product Code:     {info.get('product_code')}\n"
                f"Licensed Machine: {info.get('machine_id')}\n"
                f"Customer Name:    {info.get('customer_name') or 'N/A'}\n"
                f"Expiry:           {info.get('expiry_date')}\n"
                f"Security:         100% Valid Ed25519 Curve25519 Digital Signature"
            )
            self.test_result_box.config(text=txt, fg="#4ADE80", bg="#064E3B")
        else:
            txt = (
                f"❌ VERIFICATION REJECTED\n\n"
                f"Reason:           {msg}\n"
                f"Tested Machine:   {mid}\n"
                f"Result:           Key is invalid or does not match this Machine ID."
            )
            self.test_result_box.config(text=txt, fg="#FCA5A5", bg="#7F1D1D")

def main():
    root = tk.Tk()
    app = ActivationKeyAdminApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

