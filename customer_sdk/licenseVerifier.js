/**
 * Offline License Verification SDK for Node.js / Electron
 * 100% Offline verification using Ed25519 Public Key
 */

const crypto = require('crypto');
const os = require('os');
const fs = require('fs');

class LicenseVerifier {
    /**
     * @param {string} publicKeyHex - 32-byte Ed25519 public key as 64-char hex
     * @param {string} productCode - e.g. "BILL"
     */
    constructor(publicKeyHex, productCode) {
        this.publicKeyHex = publicKeyHex.trim();
        this.productCode = productCode.trim().toUpperCase();
    }

    /**
     * Generates a stable hardware machine identifier
     */
    static getMachineId() {
        const netInterfaces = os.networkInterfaces();
        let mac = '';
        for (const name of Object.keys(netInterfaces)) {
            for (const net of netInterfaces[name]) {
                if (!net.internal && net.mac && net.mac !== '00:00:00:00:00:00') {
                    mac = net.mac;
                    break;
                }
            }
            if (mac) break;
        }
        const raw = `${os.hostname()}::${os.platform()}::${os.arch()}::${mac}`;
        const hash = crypto.createHash('sha256').update(raw).digest('hex').toUpperCase();
        return `MCH-${hash.substring(0, 4)}-${hash.substring(4, 8)}-${hash.substring(8, 12)}-${hash.substring(12, 16)}`;
    }

    /**
     * Verifies an activation key offline
     */
    verify(activationKey, currentMachineId = null) {
        const mid = (currentMachineId || LicenseVerifier.getMachineId()).trim().toUpperCase();
        if (!activationKey || !activationKey.trim()) {
            return { isValid: false, message: 'Activation key is empty.' };
        }

        try {
            // Strip dashes
            const parts = activationKey.trim().split('-');
            const b32Data = (parts.length > 2 && parts[0].length <= 8) 
                ? parts.slice(1).join('') 
                : parts.join('');

            // Decode Base32
            const decoded = this._base32Decode(b32Data);
            if (decoded.length < 72) {
                return { isValid: false, message: 'Invalid or truncated key.' };
            }

            // Check magic
            if (decoded[0] !== 0x41 || decoded[1] !== 0x4B) { // 'AK'
                return { isValid: false, message: 'Invalid license format.' };
            }

            const expiryTs = decoded.readUInt32BE(3);
            const pLen = decoded[7];
            let offset = 8;
            const prodCode = decoded.toString('utf8', offset, offset + pLen);
            offset += pLen;

            const cLen = decoded[offset++];
            const custName = decoded.toString('utf8', offset, offset + cLen);
            offset += cLen;

            const signature = decoded.slice(offset, offset + 64);

            if (this.productCode && prodCode.toUpperCase() !== this.productCode) {
                return { isValid: false, message: `Key is for ${prodCode}, but software is ${this.productCode}.` };
            }

            // Canonical message
            const canonical = Buffer.from(`V1|${prodCode}|${mid}|${expiryTs}|${custName}`, 'utf8');

            // Verify Ed25519
            const pubKeyBuffer = Buffer.from(this.publicKeyHex, 'hex');
            const keyObject = crypto.createPublicKey({
                key: Buffer.concat([
                    Buffer.from('302a300506032b6570032100', 'hex'), // Ed25519 SPKI prefix
                    pubKeyBuffer
                ]),
                format: 'der',
                type: 'spki'
            });

            const isVerified = crypto.verify(null, canonical, keyObject, signature);
            if (!isVerified) {
                return { isValid: false, message: 'Key does not match this PC Machine ID.' };
            }

            // Check Expiry
            const nowTs = Math.floor(Date.now() / 1000);
            if (expiryTs > 0 && nowTs > expiryTs) {
                return { isValid: false, message: 'License has expired.' };
            }

            return {
                isValid: true,
                message: `ACTIVATED: Valid ${prodCode} license`,
                product: prodCode,
                customer: custName,
                machineId: mid,
                isLifetime: expiryTs === 0,
                expiryDate: expiryTs === 0 ? 'Lifetime' : new Date(expiryTs * 1000).toISOString().split('T')[0]
            };
        } catch (e) {
            return { isValid: false, message: 'Verification error: ' + e.message };
        }
    }

    _base32Decode(input) {
        const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
        const clean = input.toUpperCase().replace(/=+$/, '');
        let buffer = 0;
        let bitsLeft = 0;
        const bytes = [];

        for (const char of clean) {
            const val = alphabet.indexOf(char);
            if (val === -1) continue;
            buffer = (buffer << 5) | val;
            bitsLeft += 5;
            if (bitsLeft >= 8) {
                bytes.push((buffer >> (bitsLeft - 8)) & 0xff);
                bitsLeft -= 8;
            }
        }
        return Buffer.from(bytes);
    }
}

module.exports = { LicenseVerifier };

