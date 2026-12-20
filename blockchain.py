from block import Block
from time import time
from merkle_tree import merkle_root

class Blockchain:
    def __init__(self, difficulty=2):
        self.difficulty = difficulty
        self.chain=[]
        genesis=Block(0, ["Genesis Block"], "0"*64, int(time()), difficulty)
        genesis.mine()
        self.chain.append(genesis)

    def add_block(self, records):
        previous=self.chain[-1]
        block = Block(len(self.chain), records, previous.hash, int(time()), self.difficulty)
        block.mine()
        self.chain.append(block)
        return block

    def is_valid(self):
        if not self.chain:
            return False
        for i, block in enumerate(self.chain):
            if block.index!=i:
                return False
            if block.difficulty != self.difficulty:
                return False
            if not block.records:
                return False
            if block.merkle_root!=merkle_root(block.records):
                return False
            if block.hash!=block.calculate_hash():
                return False
            if not block.hash.startswith("0"*block.difficulty):
                return False
            if i==0:
                if block.previous_hash!="0"*64:
                    return False
            else:
                    if block.previous_hash!=self.chain[i-1].hash:
                        return False
        return True