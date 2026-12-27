import json
from pathlib import Path  
from block import Block  


def save_data(data, filename):  
    path = Path(filename)  
    temporary = path.with_suffix(path.suffix + ".tmp")  
    temporary.write_text(json.dumps(data, indent=4), encoding="utf-8")  
    temporary.replace(path)  


def save_chain(blockchain, filename):  
    data = {  
        "chain": [  
            {  
                "index": block.index,  
                "records": block.records,  
                "previous_hash": block.previous_hash,  
                "timestamp": block.timestamp,  
                "validator": block.validator,  
                "signature": block.signature,  
                "merkle_root": block.merkle_root,  
                "hash": block.hash  
            }  
            for block in blockchain.chain  
        ],  
        "accounts": blockchain.accounts,  
        "pending": blockchain.pending  
    }  

    save_data(data, filename)  


def load_blocks(filename):  
    data = json.loads(Path(filename).read_text(encoding="utf-8"))  
    blocks = []  

    for item in data["chain"]:  
        block = Block(item["index"], item["records"], item["previous_hash"], item["timestamp"], item["validator"])  
        block.hash = item["hash"]  
        block.signature = item["signature"]  
        block.merkle_root = item["merkle_root"]  
        blocks.append(block)  

    return blocks  

def load_client(filename, blockchain_class):  
    from verification import check_chain  

    data = json.loads(Path(filename).read_text(encoding="utf-8"))  
    blocks = load_blocks(filename)  

    valid, message, utxos = check_chain(blocks)  

    if not valid:  
        raise ValueError(message)  

    blockchain = blockchain_class.__new__(blockchain_class)  
    blockchain.chain = blocks  
    blockchain.utxos = utxos  
    blockchain.accounts = data["accounts"]  
    blockchain.pending = data["pending"]  

    return blockchain  