import json  
from pathlib import Path  
from copy import deepcopy  
from block import Block  
from signature import sign  
from storage import save_data, load_blocks  
from verification import check_chain  
from transactions import gen_transaction_id, gen_transaction_payload  


def find_key(wallet, address):  
    for account in wallet.values():  
        if account["address"] == address:  
            return account["private_key"]  

    raise ValueError("Key not found")  


def test_attack(data, filename, wallet):  
    item = data["chain"][-1]  

    block = Block(item["index"], item["records"], item["previous_hash"], item["timestamp"], item["validator"])  

    block.sign_block(find_key(wallet, block.validator))  

    item["merkle_root"] = block.merkle_root  
    item["hash"] = block.hash  
    item["signature"] = block.signature  

    save_data(data, filename)  

    valid, message, _ = check_chain(load_blocks(filename))  
    print(filename, ":", message)  

    if valid:  
        raise ValueError("Attack was not detected")  


def run_attacks(filename, wallet):  
    original = json.loads(Path(filename).read_text(encoding="utf-8"))  

    blocks = load_blocks(filename)  
    valid, message, utxos = check_chain(blocks[:-1])  

    if not valid:  
        raise ValueError(message)  

    position = next(i for i, tx in enumerate(original["chain"][-1]["records"]) if tx["type"] in ("transfer", "stake", "unstake"))  

    # Attack 1: Changed amount (llm)

    changed = deepcopy(original)  
    changed["chain"][-1]["records"][position]["outputs"][0]["amount"] += 1  
    test_attack(changed, "attack_amount.json", wallet)  

    # Attack 2: Double spending (llm)

    double = deepcopy(original)  
    tx = deepcopy(double["chain"][-1]["records"][position])  

    ref = tx["inputs"][0]  
    owner = utxos[(ref["tx_id"], ref["output_index"])]["address"]  

    tx["note"] = "machine-made duplicate"  
    tx["id"] = gen_transaction_id(tx)  

    signature = sign(gen_transaction_payload(tx), find_key(wallet, owner))

    for item in tx["inputs"]:  
        item["signature"] = signature  

    double["chain"][-1]["records"].insert(position + 1, tx)  
    test_attack(double, "attack_double_spend.json", wallet)  

    # Attack 3: Forged signature (llm)

    forged = deepcopy(original)  
    forged["chain"][-1]["records"][position]["inputs"][0]["signature"] = 0  
    test_attack(forged, "attack_signature.json", wallet)  

    # Attack 4: Wrong validator (llm)

    wrong = deepcopy(original)  
    current = wrong["chain"][-1]["validator"]  

    wrong["chain"][-1]["validator"] = next(account["address"] for account in wallet.values() if account["address"] != current)  

    test_attack(wrong, "attack_validator.json", wallet)  