from hash_function import sha256
from merkle_tree import merkle_root

class Block:
    def __init__(self,index,records,previous_hash,timestamp,difficulty):
        self.index = index
        self.records = records[:]
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.difficulty = difficulty
        self.nonce = 0
        self.merkle_root = merkle_root(records)
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        header = f"{self.index}|{self.previous_hash}|{self.merkle_root}|{self.timestamp}|{self.difficulty}|{self.nonce}"
        return sha256(header)

    def mine(self):
        target="0"*self.difficulty
        self.nonce=0
        self.hash = self.calculate_hash()
        while not self.hash.startswith(target):
            self.nonce+=1
            self.hash = self.calculate_hash()

        return self.hash