from hash_function import sha256  
from encryption import generate_keys, mod_exp  


def sign(message, private_key):  
    n, d = private_key  
    h = int(sha256(message), 16)  
    return mod_exp(h, d, n)  


def verify(message, signature, public_key):  
    n, e = public_key  

    if not 0 <= signature < n:  
        return False  

    h = int(sha256(message), 16)  
    result = mod_exp(signature, e, n)  

    return result == h  


if __name__ == "__main__":  
    public_key, private_key = generate_keys()  
    wrong_public_key, _ = generate_keys()  

    message = "Alisher sends 1000$ to Darina"
    signature = sign(message, private_key)  

    print("Message:", message)  
    print("Signature:", signature)  
    print("Valid signature:", verify(message, signature, public_key))  
    print("Changed message:", verify("Alisher sends 2python3 signature.py000$ to Darina", signature, public_key))
    print("Wrong public key:", verify(message, signature, wrong_public_key))  