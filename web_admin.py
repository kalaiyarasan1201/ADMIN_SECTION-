"""
Flask Web Administration Interface for Activation Key Generator
Allows managing keys from any browser locally.
Run with: python web_admin.py
Then open: http://127.0.0.1:5000
"""

import os
import sys
from datetime import datetime, timedelta
from flask import Flask, render_template_string, request, jsonify, redirect, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.crypto import CryptoEngine
from core.database import LicenseDatabase
from core.machine_id import get_machine_id

app = Flask(__name__)
crypto = CryptoEngine()
db = LicenseDatabase()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Activation Key Generator - Admin</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; }
        .font-mono { font-family: 'JetBrains Mono', monospace; }
    </style>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen">
    <!-- Navbar -->
    <header class="border-b border-slate-800 bg-slate-900/90 backdrop-blur sticky top-0 z-50">
        <div class="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
            <div class="flex items-center gap-3">
                <div class="h-10 w-10 rounded-xl bg-blue-600 flex items-center justify-center font-bold text-white shadow-lg shadow-blue-500/20">
                    🔑
                </div>
                <div>
                    <h1 class="text-xl font-bold tracking-tight text-white">ACTIVATION KEY GENERATOR</h1>
                    <p class="text-xs text-slate-400">Offline Asymmetric Ed25519 Licensing Suite</p>
                </div>
            </div>
            <div class="flex items-center gap-2">
                <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-950 text-emerald-400 border border-emerald-800">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    Ed25519 256-bit Active
                </span>
            </div>
        </div>
    </header>

    <main class="max-w-6xl mx-auto px-6 py-8 grid grid-cols-1 lg:grid-cols-12 gap-8">
        <!-- Generator Form (Left Column) -->
        <div class="lg:col-span-7 space-y-6">
            <!-- Machine ID Input Card -->
            <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
                <h2 class="text-base font-semibold text-sky-400 flex items-center gap-2 mb-4">
                    <span>1. Customer Machine ID</span>
                </h2>
                <div class="space-y-4">
                    <div>
                        <label class="block text-xs font-medium text-slate-400 mb-1.5">Machine ID (Received from customer)</label>
                        <div class="flex gap-2">
                            <input id="machineId" type="text" placeholder="e.g. MCH-82A7-X91K-P54D" value="MCH-82A7-X91K-P54D"
                                   class="font-mono text-base uppercase bg-slate-950 border border-slate-700 rounded-xl px-4 py-3 flex-1 text-white focus:outline-none focus:border-blue-500 transition">
                            <button onclick="useCurrentPcId()" class="px-3.5 py-2 text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl transition">
                                This PC
                            </button>
                        </div>
                    </div>

                    <!-- Software & Expiry Grid -->
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
                        <div>
                            <label class="block text-xs font-medium text-slate-400 mb-1.5">Software Product</label>
                            <select id="productCode" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500">
                                <option value="BILL">Billing Software (BILL)</option>
                                <option value="INV">Invoice Software (INV)</option>
                                <option value="SCH">School Software (SCH)</option>
                                <option value="POS">POS Software (POS)</option>
                                <option value="INVNT">Inventory Software (INVNT)</option>
                                <option value="CUSTOM">Custom Code...</option>
                            </select>
                        </div>
                        <div>
                            <label class="block text-xs font-medium text-slate-400 mb-1.5">License Validity</label>
                            <select id="expiryOption" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500">
                                <option value="0">Lifetime (No Expiry)</option>
                                <option value="30">30 Days</option>
                                <option value="90">90 Days</option>
                                <option value="365">1 Year (365 Days)</option>
                                <option value="730">2 Years</option>
                            </select>
                        </div>
                    </div>

                    <div>
                        <label class="block text-xs font-medium text-slate-400 mb-1.5">Customer / Company Name (Optional)</label>
                        <input id="customerName" type="text" placeholder="e.g. Acme Stores" value="Acme Retail Store"
                               class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500">
                    </div>

                    <button onclick="generateKey()" class="w-full mt-3 py-3.5 px-6 rounded-xl bg-blue-600 hover:bg-blue-500 font-bold text-white shadow-lg shadow-blue-600/30 flex items-center justify-center gap-2 transition active:scale-[0.99]">
                        <span>⚡</span> GENERATE ACTIVATION KEY
                    </button>
                </div>
            </div>

            <!-- Generated Key Output Card -->
            <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
                <div class="flex items-center justify-between mb-3">
                    <h2 class="text-base font-semibold text-sky-400">2. Generated Activation Key</h2>
                    <span id="copyToast" class="text-xs font-bold text-emerald-400 opacity-0 transition">✓ Copied to clipboard!</span>
                </div>
                <div class="relative">
                    <textarea id="keyOutput" rows="3" readonly
                              placeholder="Generated key will appear here..."
                              class="w-full font-mono text-sm bg-slate-950 border border-slate-700 rounded-xl p-4 text-sky-300 focus:outline-none select-all"></textarea>
                </div>
                <div class="flex flex-wrap gap-3 mt-4">
                    <button onclick="copyKey()" class="py-2.5 px-6 rounded-xl bg-emerald-600 hover:bg-emerald-500 font-bold text-white shadow-lg shadow-emerald-600/20 flex items-center gap-2 transition">
                        📋 COPY KEY
                    </button>
                    <button onclick="clearFields()" class="py-2.5 px-4 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-sm font-semibold transition">
                        Clear
                    </button>
                </div>
            </div>
        </div>

        <!-- Right Column: Verification Test & History -->
        <div class="lg:col-span-5 space-y-6">
            <!-- Offline Verification Test -->
            <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
                <h2 class="text-base font-semibold text-emerald-400 flex items-center gap-2 mb-2">
                    <span>🔍 Test Offline Verification</span>
                </h2>
                <p class="text-xs text-slate-400 mb-4">Simulates how the customer software verifies this key locally without internet.</p>
                <div class="space-y-3">
                    <button onclick="verifyOffline()" class="w-full py-2.5 px-4 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-sm font-bold text-white transition">
                        Run Offline Check
                    </button>
                    <div id="verifyResult" class="p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-slate-300 min-h-[90px] flex items-center justify-center text-center">
                        Click "Run Offline Check" to test current key against Machine ID.
                    </div>
                </div>
            </div>

            <!-- Public Key Card -->
            <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
                <h2 class="text-base font-semibold text-amber-400 mb-2">Public Key for Customer Apps</h2>
                <p class="text-xs text-slate-400 mb-3">Embed this public key into your customer software:</p>
                <div class="bg-slate-950 p-3 rounded-xl border border-slate-800 font-mono text-xs text-emerald-400 break-all select-all">
                    {{ public_key_hex }}
                </div>
            </div>
        </div>
    </main>

    <script>
        const CURRENT_PC_MID = "{{ current_pc_mid }}";

        function useCurrentPcId() {
            document.getElementById('machineId').value = CURRENT_PC_MID;
        }

        async function generateKey() {
            const mid = document.getElementById('machineId').value.trim();
            if (!mid) {
                alert('Please enter a Machine ID');
                return;
            }
            const product = document.getElementById('productCode').value;
            const days = parseInt(document.getElementById('expiryOption').value);
            const customer = document.getElementById('customerName').value.trim();

            const res = await fetch('/api/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ machine_id: mid, product_code: product, days: days, customer_name: customer })
            });
            const data = await res.json();
            if (data.success) {
                document.getElementById('keyOutput').value = data.activation_key;
                copyKey();
            } else {
                alert('Error: ' + data.error);
            }
        }

        function copyKey() {
            const txt = document.getElementById('keyOutput').value.trim();
            if (!txt) return;
            navigator.clipboard.writeText(txt);
            const toast = document.getElementById('copyToast');
            toast.style.opacity = '1';
            setTimeout(() => { toast.style.opacity = '0'; }, 3000);
        }

        function clearFields() {
            document.getElementById('machineId').value = '';
            document.getElementById('keyOutput').value = '';
            document.getElementById('customerName').value = '';
            document.getElementById('verifyResult').innerText = 'Ready.';
        }

        async function verifyOffline() {
            const mid = document.getElementById('machineId').value.trim();
            const key = document.getElementById('keyOutput').value.trim();
            const box = document.getElementById('verifyResult');

            if (!mid || !key) {
                box.innerHTML = '<span class="text-amber-400">Please provide both Machine ID and Key above.</span>';
                return;
            }

            const res = await fetch('/api/verify', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ machine_id: mid, activation_key: key })
            });
            const data = await res.json();
            if (data.valid) {
                box.innerHTML = `<span class="text-emerald-400 font-bold">✅ ACTIVATED & VERIFIED!</span><br><br>` +
                                `Product: ${data.info.product_code}<br>` +
                                `Machine: ${data.info.machine_id}<br>` +
                                `Expiry: ${data.info.expiry_date}<br>` +
                                `Signature: 100% Valid Ed25519 Curve25519`;
            } else {
                box.innerHTML = `<span class="text-rose-400 font-bold">❌ REJECTED</span><br><br>${data.message}`;
            }
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    pub_hex = crypto.get_public_key_hex()
    current_mid = get_machine_id()
    return render_template_string(HTML_TEMPLATE, public_key_hex=pub_hex, current_pc_mid=current_mid)

@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json() or {}
    mid = data.get("machine_id", "").strip().upper()
    prod = data.get("product_code", "BILL").strip().upper()
    days = int(data.get("days", 0))
    customer = data.get("customer_name", "").strip()

    if not mid:
        return jsonify({"success": False, "error": "Machine ID is required"}), 400

    expiry_ts = 0
    exp_str = "Lifetime"
    if days > 0:
        exp_dt = datetime.now() + timedelta(days=days)
        expiry_ts = int(exp_dt.timestamp())
        exp_str = exp_dt.strftime("%Y-%m-%d")

    try:
        key = crypto.generate_activation_key(mid, product_code=prod, expiry_ts=expiry_ts, customer_name=customer)
        db.save_license(mid, prod, key, expiry_ts=expiry_ts, expiry_date_str=exp_str, customer_name=customer)
        return jsonify({"success": True, "activation_key": key, "expiry_str": exp_str})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/verify", methods=["POST"])
def api_verify():
    data = request.get_json() or {}
    mid = data.get("machine_id", "").strip().upper()
    key = data.get("activation_key", "").strip()
    pub_hex = crypto.get_public_key_hex()

    valid, msg, info = CryptoEngine.verify_activation_key(key, mid, pub_hex)
    return jsonify({"valid": valid, "message": msg, "info": info})

if __name__ == "__main__":
    print("Starting Web Admin Suite on http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)

