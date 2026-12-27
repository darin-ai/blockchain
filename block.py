import json  
from copy import deepcopy  
from hash_function import sha256
from merkle_tree import merkle_root
from signature import sign  


class Block:
    def __init__(self, index, records, previous_hash, timestamp, validator):  
        self.index = index
        self.records = deepcopy(records)  
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.validator = validator  
        self.signature = None  
        self.merkle_root = self.calculate_merkle_root()  
        self.hash = self.calculate_hash()  

    def calculate_merkle_root(self):  
        records = [json.dumps(tx, sort_keys=True, separators=(",", ":")) for tx in self.records]  
        return merkle_root(records)  

    def header(self):  
        return f"{self.index}|{self.previous_hash}|{self.merkle_root}|{self.timestamp}|{self.validator}"  

    def calculate_hash(self):  
        return sha256(self.header())  

    def sign_block(self, private_key):  
        self.signature = sign(self.header(), private_key)
        return self.signature  