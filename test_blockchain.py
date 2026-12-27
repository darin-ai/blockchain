import unittest  
from encryption import generate_keys, encrypt, decrypt  
from signature import sign, verify  
from transactions import gen_faucet, gen_apply_confirmed, gen_transfer, gen_validate_transaction  
from pos import get_stakes, choose_validator  


class BlockchainTests(unittest.TestCase):  

    @classmethod  
    def setUpClass(cls):  
        cls.public = None  
        cls.public, cls.private = generate_keys()  
        cls.second_public, cls.second_private = generate_keys()  

    def test_encryption(self):  
        encrypted = encrypt("Hello", self.public)  
        self.assertEqual(decrypt(encrypted, self.private), "Hello")  

    def test_rsa_example(self):  
        self.assertEqual(encrypt(65, (3233, 17)), 2790)  
        self.assertEqual(decrypt(2790, (3233, 2753)), 65)  

    def test_signature(self):  
        signature = sign("Hello", self.private)  

        self.assertTrue(verify("Hello", signature, self.public))  
        self.assertFalse(verify("Changed", signature, self.public))  
        self.assertFalse(verify("Hello", signature, self.second_public))  

    def test_transaction(self):  
        sender = f"{self.public[0]}:{self.public[1]}"  
        receiver = f"{self.second_public[0]}:{self.second_public[1]}"  

        utxos = {}  
        gen_apply_confirmed(gen_faucet(sender), utxos)  

        tx = gen_transfer(sender, receiver, 30, self.private, utxos)  

        self.assertTrue(gen_validate_transaction(tx, utxos)[0])  

        gen_apply_confirmed(tx, utxos)  

        self.assertFalse(gen_validate_transaction(tx, utxos)[0])  

        with self.assertRaises(ValueError):  
            gen_transfer(sender, receiver, 500, self.private, utxos)  

    def test_pos(self):  
        utxos = {  
            ("tx1", 0): {"address": "A", "amount": 50, "locked": True},  
            ("tx2", 0): {"address": "B", "amount": 100, "locked": False}  
        }  

        self.assertEqual(get_stakes(utxos), {"A": 50})  
        self.assertEqual(choose_validator("0", 1, utxos), "A")  


if __name__ == "__main__":  
    unittest.main()  