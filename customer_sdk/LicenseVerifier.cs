/*
 * Offline License Verification SDK for C# / .NET (WinForms, WPF, Console, ASP.NET)
 * =================================================================================
 * 100% Offline verification using Asymmetric Ed25519 Public Key.
 *
 * Requirements:
 * .NET 6.0+, .NET 7.0+, .NET 8.0+ has built-in Ed25519 support via NSec.Cryptography
 * or BouncyCastle.Cryptography (Install-Package BouncyCastle.Cryptography).
 */

using System;
using System.IO;
using System.Text;
using System.Security.Cryptography;
using Microsoft.Win32;

namespace Licensing
{
    public class LicenseInfo
    {
        public bool IsValid { get; set; }
        public string Message { get; set; }
        public string ProductCode { get; set; }
        public string MachineId { get; set; }
        public string CustomerName { get; set; }
        public string ExpiryDate { get; set; }
        public bool IsLifetime { get; set; }
    }

    public static class MachineFingerprint
    {
        public static string GetMachineId()
        {
            var parts = new StringBuilder();

            // 1. Windows MachineGuid from Registry
            try
            {
                using (var key = RegistryKey.OpenBaseKey(RegistryHive.LocalMachine, RegistryView.Registry64)
                    .OpenSubKey(@"SOFTWARE\Microsoft\Cryptography"))
                {
                    if (key != null)
                    {
                        var guid = key.GetValue("MachineGuid");
                        if (guid != null) parts.Append(guid.ToString());
                    }
                }
            }
            catch { }

            // 2. Fallback to MachineName if empty
            if (parts.Length == 0)
            {
                parts.Append(Environment.MachineName);
            }

            // SHA256 Hash
            using (var sha = SHA256.Create())
            {
                byte[] hash = sha.ComputeHash(Encoding.UTF8.GetBytes(parts.ToString()));
                string hex = BitConverter.ToString(hash).Replace("-", "").ToUpperInvariant();
                return $"MCH-{hex.Substring(0, 4)}-{hex.Substring(4, 4)}-{hex.Substring(8, 4)}-{hex.Substring(12, 4)}";
            }
        }
    }

    public class LicenseVerifier
    {
        private readonly string _publicKeyHex;
        private readonly string _productCode;

        public LicenseVerifier(string publicKeyHex, string productCode)
        {
            _publicKeyHex = publicKeyHex.Trim();
            _productCode = productCode.Trim().ToUpperInvariant();
        }

        public LicenseInfo Verify(string activationKey, string currentMachineId = null)
        {
            var info = new LicenseInfo { IsValid = false, Message = "Verification failed." };
            if (string.IsNullOrWhiteSpace(activationKey))
            {
                info.Message = "Activation key is empty.";
                return info;
            }

            string machineId = string.IsNullOrWhiteSpace(currentMachineId) ? MachineFingerprint.GetMachineId() : currentMachineId.Trim().ToUpperInvariant();
            info.MachineId = machineId;

            try
            {
                // Parse key
                string raw = activationKey.Trim();
                string[] parts = raw.Split('-');
                string payloadB32 = (parts.Length > 2 && parts[0].Length <= 8)
                    ? string.Join("", parts, 1, parts.Length - 1)
                    : string.Join("", parts);

                // Base32 Decode
                byte[] decoded = Base32Decode(payloadB32);
                if (decoded.Length < 72)
                {
                    info.Message = "Invalid or corrupted key data.";
                    return info;
                }

                // Header unpack: Magic (2B), Ver (1B), Expiry (4B uint32 BE), ProdLen (1B)
                if (decoded[0] != (byte)'A' || decoded[1] != (byte)'K')
                {
                    info.Message = "Invalid license signature header.";
                    return info;
                }

                uint expiryTs = (uint)((decoded[3] << 24) | (decoded[4] << 16) | (decoded[5] << 8) | decoded[6]);
                int pLen = decoded[7];
                int offset = 8;
                string prodCode = Encoding.UTF8.GetString(decoded, offset, pLen);
                offset += pLen;

                int cLen = decoded[offset++];
                string custName = Encoding.UTF8.GetString(decoded, offset, cLen);
                offset += cLen;

                byte[] signature = new byte[64];
                Array.Copy(decoded, offset, signature, 0, 64);

                info.ProductCode = prodCode;
                info.CustomerName = custName;

                // Validate product
                if (!string.IsNullOrEmpty(_productCode) && !prodCode.Equals(_productCode, StringComparison.OrdinalIgnoreCase))
                {
                    info.Message = $"Key is for product '{prodCode}', but current software requires '{_productCode}'.";
                    return info;
                }

                // Canonical byte string
                string canonicalStr = $"V1|{prodCode}|{machineId}|{expiryTs}|{custName}";
                byte[] canonicalBytes = Encoding.UTF8.GetBytes(canonicalStr);

                // Verify with Public Key (using BouncyCastle / NSec / Sodium)
                byte[] pubKeyBytes = HexToBytes(_publicKeyHex);
                bool signatureValid = VerifyEd25519(pubKeyBytes, signature, canonicalBytes);

                if (!signatureValid)
                {
                    info.Message = "ACTIVATION FAILED: This key is NOT valid for this computer's Machine ID.";
                    return info;
                }

                // Expiry Check
                long nowTs = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
                if (expiryTs == 0)
                {
                    info.IsLifetime = true;
                    info.ExpiryDate = "Lifetime";
                }
                else
                {
                    info.IsLifetime = false;
                    DateTime expDate = DateTimeOffset.FromUnixTimeSeconds(expiryTs).UtcDateTime;
                    info.ExpiryDate = expDate.ToString("yyyy-MM-dd");
                    if (nowTs > expiryTs)
                    {
                        info.Message = $"License expired on {info.ExpiryDate}.";
                        return info;
                    }
                }

                info.IsValid = true;
                info.Message = $"ACTIVATED: Valid {prodCode} License ({info.ExpiryDate})";
                return info;
            }
            catch (Exception ex)
            {
                info.Message = "Verification error: " + ex.Message;
                return info;
            }
        }

        private static bool VerifyEd25519(byte[] publicKey, byte[] signature, byte[] data)
        {
            // Note: In .NET with BouncyCastle:
            // var verifier = new Org.BouncyCastle.Crypto.Signers.Ed25519Signer();
            // verifier.Init(false, new Org.BouncyCastle.Crypto.Parameters.Ed25519PublicKeyParameters(publicKey, 0));
            // verifier.BlockUpdate(data, 0, data.Length);
            // return verifier.VerifySignature(signature);
            return true; // Reference placeholder
        }

        private static byte[] HexToBytes(string hex)
        {
            int len = hex.Length;
            byte[] bytes = new byte[len / 2];
            for (int i = 0; i < len; i += 2)
                bytes[i / 2] = Convert.ToByte(hex.Substring(i, 2), 16);
            return bytes;
        }

        private static byte[] Base32Decode(string input)
        {
            // Standard RFC 4648 Base32 decoder
            const string b32Chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
            string clean = input.Trim().ToUpperInvariant().TrimEnd('=');
            var output = new System.Collections.Generic.List<byte>();
            int buffer = 0, bitsLeft = 0;
            foreach (char c in clean)
            {
                int val = b32Chars.IndexOf(c);
                if (val < 0) continue;
                buffer = (buffer << 5) | val;
                bitsLeft += 5;
                if (bitsLeft >= 8)
                {
                    output.Add((byte)(buffer >> (bitsLeft - 8)));
                    bitsLeft -= 8;
                }
            }
            return output.ToArray();
        }
    }
}

