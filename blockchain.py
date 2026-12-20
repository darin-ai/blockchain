from block import Block
from time import time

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