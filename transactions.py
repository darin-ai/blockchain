from signature import verify
from signature import sign
from encryption import generate_keys
import json
from datetime import datetime, timezone  
from hash_function import sha256  


def gen_transaction_payload(gen_tx):  
    gen_data = {  
        "type": gen_tx["type"],  
        "inputs": [  
            {"tx_id": gen_input["tx_id"],  
             "output_index": gen_input["output_index"]}  
            for gen_input in gen_tx["inputs"]  
        ],  
        "outputs": gen_tx["outputs"],  
        "note": gen_tx["note"],  
        "timestamp": gen_tx["timestamp"]  
    }  

    return json.dumps(gen_data, sort_keys=True, separators=(",", ":"))  


def gen_transaction_id(gen_tx):  
    return sha256(gen_transaction_payload(gen_tx))  


def gen_faucet(gen_address):  
    gen_tx = {  
        "type": "faucet",  
        "inputs": [],  
        "outputs": [  
            {"address": gen_address, "amount": 100, "locked": False}  
        ],  
        "note": "New account",  
        "timestamp": datetime.now(timezone.utc).isoformat()  
    }  

    gen_tx["id"] = gen_transaction_id(gen_tx)  

    return gen_tx  

def gen_apply_confirmed(gen_tx, gen_utxos):  
    for gen_input in gen_tx["inputs"]:  
        gen_key = (gen_input["tx_id"], gen_input["output_index"])  
        del gen_utxos[gen_key]  

    for gen_index, gen_output in enumerate(gen_tx["outputs"]):  
        gen_key = (gen_tx["id"], gen_index)  
        gen_utxos[gen_key] = gen_output.copy()  


def gen_get_available_balance(gen_address, gen_utxos):  
    gen_balance = 0  

    for gen_output in gen_utxos.values():  
        if gen_output["address"] == gen_address and not gen_output["locked"]:  
            gen_balance += gen_output["amount"]  

    return gen_balance  

def gen_transfer(gen_sender, gen_receiver, gen_amount, gen_private_key, gen_utxos):  
    if type(gen_amount) is not int or gen_amount <= 0:  
        raise ValueError("Invalid amount")  

    gen_inputs = []  
    gen_total = 0  

    for gen_key, gen_output in gen_utxos.items():  
        if gen_output["address"] == gen_sender and not gen_output["locked"]:  
            gen_inputs.append({  
                "tx_id": gen_key[0],  
                "output_index": gen_key[1]  
            })  

            gen_total += gen_output["amount"]  

            if gen_total >= gen_amount:  
                break  

    if gen_total < gen_amount:  
        raise ValueError("Insufficient balance")  

    gen_outputs = [  
        {"address": gen_receiver, "amount": gen_amount, "locked": False}  
    ]  

    gen_change = gen_total - gen_amount  

    if gen_change > 0:  
        gen_outputs.append({  
            "address": gen_sender,  
            "amount": gen_change,  
            "locked": False  
        })  

    gen_tx = {  
        "type": "transfer",  
        "inputs": gen_inputs,  
        "outputs": gen_outputs,  
        "note": "machine-made",  
        "timestamp": datetime.now(timezone.utc).isoformat()  
    }  

    gen_tx["id"] = gen_transaction_id(gen_tx)  
    gen_signature = sign(gen_transaction_payload(gen_tx), gen_private_key)

    for gen_input in gen_tx["inputs"]:  
        gen_input["signature"] = gen_signature  

    return gen_tx  

def gen_validate_transaction(gen_tx, gen_utxos, gen_reserved=()):  
    try:  
        gen_type = gen_tx["type"]  

        if gen_type not in ("transfer", "stake", "unstake"):  
            return False, "Invalid transaction type"  

        if gen_tx["id"] != gen_transaction_id(gen_tx):  
            return False, "Invalid transaction ID"  

        if not gen_tx["inputs"] or not gen_tx["outputs"]:  
            return False, "Empty inputs or outputs"  

        gen_reserved = set(gen_reserved)  
        gen_seen = set()  
        gen_input_total = 0  
        gen_output_total = 0  
        gen_sender = None  

        gen_message = gen_transaction_payload(gen_tx)  

        for gen_input in gen_tx["inputs"]:  
            gen_key = (gen_input["tx_id"], gen_input["output_index"])  

            if gen_key in gen_seen or gen_key in gen_reserved:  
                return False, "Double spending"  

            if gen_key not in gen_utxos:  
                return False, "Input spent or not found"  

            gen_seen.add(gen_key)  
            gen_previous = gen_utxos[gen_key]  
            gen_owner = gen_previous["address"]  

            if gen_sender is None:  
                gen_sender = gen_owner  

            if gen_owner != gen_sender:  
                return False, "Wrong input owner"  

            if gen_type == "unstake":  
                if not gen_previous["locked"]:  
                    return False, "Input is not locked"  
            elif gen_previous["locked"]:  
                return False, "Coins are locked"  

            gen_public_key = tuple(map(int, gen_owner.split(":")))  

            if not verify(gen_message, gen_input["signature"], gen_public_key):
                return False, "Wrong signature"  

            gen_input_total += gen_previous["amount"]  

        for gen_output in gen_tx["outputs"]:  
            gen_amount = gen_output["amount"]  

            if type(gen_amount) is not int or gen_amount <= 0:  
                return False, "Invalid amount"  

            if type(gen_output["locked"]) is not bool:  
                return False, "Invalid locked status"  

            if gen_type != "stake" and gen_output["locked"]:  
                return False, "Invalid locked output"  

            if gen_type in ("stake", "unstake") and gen_output["address"] != gen_sender:  
                return False, "Wrong output owner"  

            gen_output_total += gen_amount  

        if gen_input_total != gen_output_total:  
            return False, "Inputs and outputs are not equal"  

        if gen_type == "stake" and not any(gen_o["locked"] for gen_o in gen_tx["outputs"]):  
            return False, "No locked output"  

        if gen_type == "unstake":  
            gen_total_locked = sum(gen_o["amount"] for gen_k, gen_o in gen_utxos.items() if gen_o["locked"] and gen_k not in gen_reserved)  

            if gen_total_locked - gen_input_total <= 0:  
                return False, "No validators would remain"  

        return True, "Valid transaction"  

    except (KeyError, ValueError, TypeError):  
        return False, "Invalid transaction data"  

if __name__ == "__main__":  
    gen_utxos = {}  

    gen_alisher_public, gen_alisher_private = generate_keys()
    gen_darina_public, _ = generate_keys()

    gen_alisher = f"{gen_alisher_public[0]}:{gen_alisher_public[1]}"  
    gen_darina = f"{gen_darina_public[0]}:{gen_darina_public[1]}"  

    gen_apply_confirmed(gen_faucet(gen_alisher), gen_utxos)  
    gen_apply_confirmed(gen_faucet(gen_darina), gen_utxos)  

    gen_tx = gen_transfer(gen_alisher, gen_darina, 30, gen_alisher_private, gen_utxos)  

    gen_valid, gen_reason = gen_validate_transaction(gen_tx, gen_utxos)

    print("Valid signature:", gen_valid)  

    if gen_valid:  
        gen_apply_confirmed(gen_tx, gen_utxos)  

    print("Alisher balance:", gen_get_available_balance(gen_alisher, gen_utxos))
    print("Darina balance:", gen_get_available_balance(gen_darina, gen_utxos))
    print("Double spend:", gen_validate_transaction(gen_tx, gen_utxos))

    try:  
        gen_transfer(gen_alisher, gen_darina, 500, gen_alisher_private, gen_utxos)  
    except ValueError as gen_error:  
        print(gen_error)  