import random

rng = random.SystemRandom()


def mod_exp(base, exponent, modulus):
    result = 1 % modulus
    base %= modulus

    while exponent > 0:
        if exponent % 2 == 1:
            result = result * base % modulus

        base = base * base % modulus
        exponent //= 2

    return result


def is_prime(n, rounds=24):
    if n in (2, 3):
        return True

    if n < 2 or n % 2 == 0:
        return False

    d = n - 1
    s = 0

    while d % 2 == 0:
        d //= 2
        s += 1

    for _round_index in range(rounds):
        a = rng.randrange(2, n - 1)
        x = mod_exp(a, d, n)

        if x in (1, n - 1):
            continue

        for _j in range(s - 1):
            x = x * x % n

            if x == n - 1:
                break
        else:
            return False

    return True


def generate_prime(bits):
    while True:
        p = rng.getrandbits(bits)
        p |= (1 << (bits - 1)) | 1

        if is_prime(p):
            return p


def extended_gcd(a, b):
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1

    while r != 0:
        q = old_r // r

        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t

    return old_r, old_s, old_t


def generate_keys():
    e = 65537

    while True:
        p = generate_prime(256)
        q = generate_prime(256)
        n = p * q

        if p == q or n.bit_length() < 512:
            continue

        phi = (p - 1) * (q - 1)
        gcd, x, _ = extended_gcd(e, phi)

        if gcd == 1:
            d = x % phi
            return (n, e), (n, d)


def encrypt(message, public_key):
    n, e = public_key

    if isinstance(message, int):
        if not 0 <= message < n:
            raise ValueError("Message out of range")

        return mod_exp(message, e, n)

    data = message.encode("utf-8")
    size = (n.bit_length() - 1) // 8 - 1

    if size <= 0:
        raise ValueError("Key too small for text")

    encrypted = []

    for i in range(0, len(data), size):
        chunk = b"\x01" + data[i:i + size]
        number = int.from_bytes(chunk, "big")
        encrypted.append(mod_exp(number, e, n))

    return encrypted


def decrypt(ciphertext, private_key):
    n, d = private_key

    if isinstance(ciphertext, int):
        if not 0 <= ciphertext < n:
            return None

        return mod_exp(ciphertext, d, n)

    data = bytearray()

    for c in ciphertext:
        if not 0 <= c < n:
            return None

        number = mod_exp(c, d, n)
        chunk = number.to_bytes((number.bit_length() + 7) // 8, "big")

        if not chunk.startswith(b"\x01"):
            return None

        data.extend(chunk[1:])

    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


if __name__ == "__main__":
    public, private = generate_keys()
    _, wrong_private = generate_keys()

    message = "Hello, blockchain!"
    cipher = encrypt(message, public)

    print("Key size:", public[0].bit_length())
    print("Original message:", message)
    print("Encrypted:", cipher)
    print("Decrypted:", decrypt(cipher, private))

    print("Wrong key rejected:", decrypt(cipher, wrong_private) != message)

    print("RSA example:", encrypt(65, (3233, 17)))
    print("Decrypted example:", decrypt(2790, (3233, 2753)))