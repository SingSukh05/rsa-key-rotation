import os
import sys
import base64

from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding

def get_keys(old_key_file="old_private_key.pem", new_key_file="new_public_key.pem"):
    with open(old_key_file, "rb") as f:
        old_key = serialization.load_pem_private_key(f.read(), password=None)
    with open(new_key_file, "rb") as f:
        new_key = serialization.load_pem_public_key(f.read())
    return old_key, new_key

def decrypt(old_key, data):
    size = old_key.key_size // 8
    if len(data) != size:
        try:
            data = base64.b64decode(data)
            if len(data) != size:
                raise ValueError
        except:
            print("Error: Encrypted data size is wrong.")
            sys.exit(1)

    return old_key.decrypt(
        data,
        padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    )

def encrypt(new_key, data):
    return new_key.encrypt(
        data,
        padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    )

def handle_one(old_key, new_key):
    files = sorted([f for f in os.listdir("user_profiles") if f.endswith(".bin")])
    if not files:
        print("No .bin files found.")
        return

    file = files[0]
    with open(os.path.join("user_profiles", file), "rb") as f:
        enc_data = f.read()

    try:
        dec_data = decrypt(old_key, enc_data)
    except:
        print("Could not decrypt.")
        return

    print("Decrypted data:")
    try:
        print(dec_data.decode())
    except:
        print(dec_data)

    new_enc = encrypt(new_key, dec_data)
    print("\nNew encrypted data (base64):")
    print(base64.b64encode(new_enc).decode())

    os.makedirs("new_user_profile", exist_ok=True)
    with open(os.path.join("new_user_profile", file), "wb") as f:
        f.write(new_enc)

    print("Saved to new_user_profile.")

def handle_all(old_key, new_key):
    files = sorted([f for f in os.listdir("user_profiles") if f.endswith(".bin")])
    if not files:
        print("No .bin files found.")
        return

    os.makedirs("new_user_profiles", exist_ok=True)

    for file in files:
        with open(os.path.join("user_profiles", file), "rb") as f:
            enc_data = f.read()

        try:
            dec_data = decrypt(old_key, enc_data)
        except:
            print(f"Error decrypting {file}")
            continue

        new_enc = encrypt(new_key, dec_data)
        with open(os.path.join("new_user_profiles", file), "wb") as f:
            f.write(new_enc)

        print(f"Done: {file}")

def main():
    if len(sys.argv) < 3:
        print("Usage: python index.py -action [onefile | allfiles]")
        return

    old_key, new_key = get_keys()

    if sys.argv[1] == "-action":
        if sys.argv[2] == "onefile":
            handle_one(old_key, new_key)
        elif sys.argv[2] == "allfiles":
            handle_all(old_key, new_key)
        else:
            print("Unknown action.")
    else:
        print("Wrong command format.")

if __name__ == "__main__":
    main()
