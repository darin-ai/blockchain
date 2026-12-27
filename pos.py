from datetime import datetime, timezone  
from signature import sign  
from transactions import gen_transfer, gen_transaction_id, gen_transaction_payload  
from hash_function import sha256  


def get_stakes(utxos):  
    stakes = {}  

    for output in utxos.values():  
        if output["locked"]:  
            address = output["address"]  
            stakes[address] = stakes.get(address, 0) + output["amount"]  

    return stakes  


def choose_validator(previous_hash, block_number, utxos):  
    stakes = get_stakes(utxos)  
    total_stake = sum(stakes.values())  

    if total_stake == 0:  
        raise ValueError("No validators")  

    seed = int(sha256(previous_hash + str(block_number)), 16)  
    ticket = seed % total_stake  

    cumulative = 0  

    for address in sorted(stakes):  
        cumulative += stakes[address]  

        if cumulative > ticket:  
            return address  

def sign_transaction(tx, private_key):  
    tx["id"] = gen_transaction_id(tx)  
    signature = sign(gen_transaction_payload(tx), private_key)  

    for item in tx["inputs"]:  
        item["signature"] = signature  

    return tx  


def stake(address, amount, private_key, utxos):  
    tx = gen_transfer(address, address, amount, private_key, utxos)  
    tx["type"] = "stake"  
    tx["outputs"][0]["locked"] = True  

    return sign_transaction(tx, private_key)  


def unstake(address, tx_id, output_index, private_key, utxos):  
    key = (tx_id, output_index)  

    if key not in utxos:  
        raise ValueError("Output not found")  

    output = utxos[key]  

    if output["address"] != address or not output["locked"]:  
        raise ValueError("Invalid locked output")  

    tx = {  
        "type": "unstake",  
        "inputs": [  
            {"tx_id": tx_id, "output_index": output_index}  
        ],  
        "outputs": [  
            {"address": address, "amount": output["amount"], "locked": False}  
        ],  
        "note": "Unstake coins",  
        "timestamp": datetime.now(timezone.utc).isoformat()  
    }  

    return sign_transaction(tx, private_key)  


if __name__ == "__main__":  
    utxos = {  
        ("tx1", 0): {"address": "A", "amount": 50, "locked": True},  
        ("tx2", 0): {"address": "B", "amount": 30, "locked": True},  
        ("tx3", 0): {"address": "C", "amount": 20, "locked": True}  
    }  

    print("Stakes:", get_stakes(utxos))  
    print("Selected validator:", choose_validator("0", 1, utxos))  