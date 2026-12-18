# Activation Key Generator - Admin Software & Licensing Suite

A secure, offline-first software activation and licensing management suite built on **asymmetric cryptography (Ed25519)**.

---

## 🚀 Key Highlights & Security Guarantees

1. **Hardware-Locked**: Every generated Activation Key is cryptographically bound to the customer's hardware **Machine ID** (e.g. `MCH-82A7-X91K-P54D`). A key generated for Machine A will **never** activate Machine B.
2. **100% Offline Local Verification**: No server or internet connection is required on the customer PC. Verification is performed offline in milliseconds.
3. **True Asymmetric Cryptography (Ed25519)**:
   - **Admin Generator** possesses the **Private Signing Key** (`keys/admin_private.pem`).
   - **Customer Applications** only contain the **Public Verification Key** (`keys/public_key.hex`).
   - Even if customers decompile or reverse-engineer your software, they **cannot forge** license keys because forging requires the private key, which never leaves your computer.
4. **Multi-Product Support**: Easily generate keys for different software products:
   - Billing Software (`BILL`)
   - Invoice Software (`INV`)
   - School Management (`SCH`)
   - POS Software (`POS`)
   - Inventory Management (`INVNT`)
   - Any custom product code
   A key generated for Billing Software cannot activate your POS or Invoice software.
5. **Flexible Validity**: Supports **Lifetime** licenses or time-limited licenses (30 days, 90 days, 1 year, etc.).
6. **Built-in License History & Search**: Automatically archives every generated license in an SQLite database (`data/licenses.db`) with full search and CSV export.

---

## 📁 System Architecture

```text
d:\admin\
├── admin_gui.py                 # Primary Windows Desktop Admin Generator (Tkinter GUI)
├── web_admin.py                 # Browser-based Web Admin Dashboard (Flask)
├── customer_app_demo.py         # Realistic Customer Software Demo (Billing v3.0)
│
├── core\
│   ├── crypto.py                # Ed25519 asymmetric signing & verification engine
│   ├── machine_id.py            # Hardware fingerprinting (Windows MachineGuid, BIOS, CPU)
│   └── database.py              # SQLite license history, search, and CSV export
│
├── keys\
│   ├── admin_private.pem        # ⚠️ ADMIN PRIVATE KEY (KEEP SAFE - NEVER DISTRIBUTE!)
│   ├── public_key.hex           # 32-byte Public Key Hex (EMBED IN CUSTOMER SOFTWARE)
│   └── public_key.pem           # Public Key in standard PEM format
│
├── customer_sdk\
│   ├── license_verifier.py      # Python customer integration module
│   ├── LicenseVerifier.cs       # C# / .NET customer integration class (WinForms/WPF)
│   └── licenseVerifier.js       # Node.js / Electron customer integration
│
├── Run_Admin_Generator.bat      # 1-Click launcher for Desktop Admin GUI
├── Run_Customer_Demo.bat        # 1-Click launcher for Customer Software Demo
└── Run_Web_Admin.bat            # 1-Click launcher for Web Admin Dashboard
```

---

## 🔄 The Complete Flow

```text
Customer PC                              Admin (You)
────────────────────────────────────────────────────────────────────────────
1. Customer installs your software.
2. Software generates Machine ID:
   (e.g. MCH-82A7-X91K-P54D)
3. Customer copies & sends ID to you.
                                         4. Open "Activation Key Generator"
                                         5. Paste customer's Machine ID
                                         6. Select Product & Expiry
                                         7. Click [ GENERATE ACTIVATION KEY ]
                                         8. Click [ COPY KEY ]
                                         9. Send Activation Key to customer
10. Customer pastes Activation Key.
11. Customer clicks [ ACTIVATE ].
12. Software computes local Machine ID,
    verifies Ed25519 signature offline,
    and checks expiry.
13. ✅ ACTIVATED permanently.
```

---

## 🖥️ How to Run

### 1. Launch Admin Key Generator (Desktop GUI)
Double-click `Run_Admin_Generator.bat` or run:
```powershell
python admin_gui.py
```

### 2. Test Customer Activation Experience
Double-click `Run_Customer_Demo.bat` or run:
```powershell
python customer_app_demo.py
```
*Try copying the Machine ID from the Customer Demo into the Admin Generator, generating a key, and activating. Then try changing a character to see the cryptographic rejection in action!*

### 3. Launch Web Admin Dashboard
Double-click `Run_Web_Admin.bat` or run:
```powershell
python web_admin.py
```
Open your browser at `http://127.0.0.1:5000`.

---

## 💻 How to Integrate Into Your Customer Software

### Option A: Python Software (Billing, POS, etc.)
Copy `customer_sdk/license_verifier.py` into your software project:

```python
from customer_sdk.license_verifier import OfflineLicenseClient, get_machine_id

# 1. Embed your Public Key (from keys/public_key.hex):
PUBLIC_KEY_HEX = "37573238A1751D2883FAA5141C6905DA9BD27CA54461BF0202B6DC5227BEAF2E"
PRODUCT_CODE = "BILL"

client = OfflineLicenseClient(PUBLIC_KEY_HEX, PRODUCT_CODE)

# 2. Show Machine ID to user during activation dialog:
user_machine_id = get_machine_id()
print(f"Your Machine ID: {user_machine_id}")

# 3. When user inputs key:
is_valid, message, info = client.activate_and_save(activation_key)
if is_valid:
    print(f"Software Activated! Expiry: {info['expiry']}")
else:
    print(f"Activation Failed: {message}")

# 4. Check status on software startup:
is_active, msg, info = client.is_activated()
if not is_active:
    # Show activation window
    pass
```

### Option B: C# / .NET Software (WinForms, WPF)
Include `customer_sdk/LicenseVerifier.cs` in your Visual Studio project:

```csharp
using Licensing;

string publicKeyHex = "37573238A1751D2883FAA5141C6905DA9BD27CA54461BF0202B6DC5227BEAF2E";
var verifier = new LicenseVerifier(publicKeyHex, "BILL");

// Get PC Machine ID
string machineId = MachineFingerprint.GetMachineId();

// Verify entered key
var result = verifier.Verify(customerEnteredKey);
if (result.IsValid) {
    MessageBox.Show("Software activated successfully!");
} else {
    MessageBox.Show(result.Message);
}
```

---

## 🔒 Security Best Practices

1. **Protect `keys/admin_private.pem`**: Back up this file securely. If lost, you cannot generate new keys for existing software versions. If leaked, an attacker could sign keys.
2. **Never ship the private key**: Only distribute the public key (`keys/public_key.hex`). The customer software only needs to verify signatures, never create them.

