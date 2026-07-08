# RSA Key Rotation — Bulk Re-Encryption Tool

A Python tool that performs **cryptographic key rotation** over a store of encrypted
files: it decrypts data protected by a *retired* RSA key pair and re-encrypts it under a
*new* public key — the exact operation an organization runs when a private key is
compromised, an employee leaves, or a key reaches end-of-life.

Built with the industry-standard [`cryptography`](https://cryptography.io) library using
**RSA-OAEP with SHA-256**.

---

## The scenario

You inherit a directory of **1,000 encrypted user-profile files** locked with an old key
pair. The old key must be decommissioned. Every file has to be transparently migrated to a
new key pair — without losing data and without leaving plaintext lying around.

That's **key rotation**, and it's a core part of real key management (PKI, secrets
management, HSM lifecycles).

## How it works

```
old_private_key ──▶ decrypt(OAEP/SHA-256) ──▶ plaintext ──▶ encrypt(OAEP/SHA-256) ──▶ new_public_key
```

- Loads the **old private key** (to decrypt) and the **new public key** (to re-encrypt)
- Uses **RSA-OAEP** padding with an **MGF1/SHA-256** mask — modern, chosen-ciphertext-safe
  padding (not the broken PKCS#1 v1.5)
- Validates ciphertext block size and transparently handles base64-encoded input
- Two modes:
  - `onefile` — rotate a single profile (with plaintext preview for verification)
  - `allfiles` — batch-rotate the entire store into `new_user_profiles/`

## Usage

```bash
pip install -r requirements.txt

python3 rsa_key_rotation.py -action onefile     # rotate + preview one file
python3 rsa_key_rotation.py -action allfiles    # rotate the whole store
```

## 🔐 A deliberate security decision

**The private keys are intentionally *not* committed to this repository.** Committing a
private key — even a throwaway one — is exactly the mistake this project is about
preventing, and secret-scanning tools (rightly) flag it. This repo ships:

- ✅ the rotation **code**
- ✅ the **new public key** (`new_public_key.pem`)
- ✅ three **sample encrypted profiles** in `sample_profiles/` to show the data format
- ❌ **no** private keys

To run a full end-to-end decrypt/re-encrypt you'd supply your own `old_private_key.pem`.
That's the point: keys live in a secrets manager, never in source control.

## What it demonstrates

`Python` · applied cryptography · **RSA** · **OAEP / MGF1 / SHA-256** padding · public-key
infrastructure (PKI) · **key rotation & lifecycle management** · the `cryptography`
library · secure secrets handling

---

*Part of my B.S. in Cybersecurity coursework at Purdue University Indianapolis.*
