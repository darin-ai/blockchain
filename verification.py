from signature import verify
from pos import choose_validator  
from transactions import gen_transaction_id, gen_validate_transaction, gen_apply_confirmed  


def check_address(address):  
    n, e = map(int, address.split(":"))  

    if n.bit_length() < 512 or not 1 < e < n:  
        raise ValueError("Invalid public key")  

    if address != f"{n}:{e}":  
        raise ValueError("Invalid address")  

    return n, e  


def check_mint(tx, amount, locked, receiver=None):  
    if tx["inputs"] or len(tx["outputs"]) != 1:  
        raise ValueError("Invalid special transaction")  

    output = tx["outputs"][0]  

    if type(output["amount"]) is not int or output["amount"] != amount:  
        raise ValueError("Wrong coin amount")  

    if output["locked"] is not locked:  
        raise ValueError("Wrong locked status")  

    address = output["address"]  
    check_address(address)  

    if receiver is not None and address != receiver:  
        raise ValueError("Wrong reward receiver")  

    return address  


def check_chain(chain):  
    utxos = {}  
    accounts = set()  
    seen_ids = set()  
    block_index = 0  

    try:  
        if not chain:  
            raise ValueError("Empty blockchain")  

        for block_index, block in enumerate(chain):  
            if block.index != block_index:  
                raise ValueError("Wrong block number")  

            expected_previous = "0" * 64 if block_index == 0 else chain[block_index - 1].hash  

            if block.previous_hash != expected_previous:  
                raise ValueError("Wrong previous hash")  

            if block.merkle_root != block.calculate_merkle_root():  
                raise ValueError("Wrong Merkle root")  

            if block.hash != block.calculate_hash():  
                raise ValueError("Wrong block hash")  

            if not block.records:  
                raise ValueError("Empty block")  

            if block_index == 0:  
                if block.validator is not None or block.signature is not None:  
                    raise ValueError("Invalid genesis block")  

                if len(block.records) != 1 or block.records[0]["type"] != "genesis":  
                    raise ValueError("Wrong genesis transaction")  

            else:  
                expected_validator = choose_validator(block.previous_hash, block.index, utxos)  

                if block.validator != expected_validator:  
                    raise ValueError("Wrong validator")  

                public_key = check_address(block.validator)  

                if not verify(block.header(), block.signature, public_key):  
                    raise ValueError("Wrong block signature")  

            reward_count = 0  

            for tx in block.records:  
                if tx["id"] != gen_transaction_id(tx):  
                    raise ValueError("Wrong transaction ID")  

                if tx["id"] in seen_ids:  
                    raise ValueError("Duplicate transaction")  

                tx_type = tx["type"]  

                if tx_type == "genesis":  
                    if block_index != 0:  
                        raise ValueError("Unexpected genesis transaction")  

                    address = check_mint(tx, 50, True)  
                    accounts.add(address)  

                elif tx_type == "faucet":  
                    address = check_mint(tx, 100, False)  

                    if address in accounts:  
                        raise ValueError("Duplicate faucet")  

                    accounts.add(address)  

                elif tx_type == "reward":  
                    if block_index == 0:  
                        raise ValueError("Unexpected reward")  

                    check_mint(tx, 10, False, block.validator)  
                    reward_count += 1  

                else:  
                    valid, reason = gen_validate_transaction(tx, utxos)  

                    if not valid:  
                        raise ValueError(reason)  

                    for output in tx["outputs"]:  
                        if output["address"] not in accounts:  
                            raise ValueError("Unknown account")  

                gen_apply_confirmed(tx, utxos)  
                seen_ids.add(tx["id"])  

            if block_index > 0 and reward_count != 1:  
                raise ValueError("Wrong number of rewards")  

            total_coins = sum(output["amount"] for output in utxos.values())  
            expected_coins = 50 + 100 * (len(accounts) - 1) + 10 * block_index  

            if total_coins != expected_coins:  
                raise ValueError("Wrong total coins")  

        return True, "Blockchain verified ", utxos  

    except (ValueError, KeyError, TypeError, AttributeError, IndexError) as error:  
        return False, f"Block {block_index}: {error} ", {}

    