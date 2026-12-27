from block import Block
from time import time
from copy import deepcopy  
from datetime import datetime, timezone  
from encryption import generate_keys  
from signature import verify  
from pos import choose_validator
from pos import stake, unstake, get_stakes
from verification import check_chain
from storage import save_chain, load_blocks
from attacks import run_attacks

from transactions import (  
    gen_transaction_id,  
    gen_faucet,  
    gen_apply_confirmed,  
    gen_validate_transaction,  
    gen_get_available_balance  
)  


def mint_transaction(tx_type, address, amount, locked):  
    tx = {  
        "type": tx_type,  
        "inputs": [],  
        "outputs": [  
            {"address": address, "amount": amount, "locked": locked}  
        ],  
        "note": tx_type,  
        "timestamp": datetime.now(timezone.utc).isoformat()  
    }  

    tx["id"] = gen_transaction_id(tx)  
    return tx  


class Blockchain:
    def __init__(self, starting_address):  
        self.chain = []
        self.utxos = {}  
        self.pending = []  
        self.accounts = {starting_address: "nurali"}  

        genesis_tx = mint_transaction("genesis", starting_address, 50, True)  

        genesis = Block(0, [genesis_tx], "0" * 64, int(time()), None)  

        self.chain.append(genesis)
        gen_apply_confirmed(genesis_tx, self.utxos)  

    def queue_account(self, name, address):  
        if address in self.accounts:  
            raise ValueError("Account already exists")  

        self.accounts[address] = name  
        tx = gen_faucet(address)  
        self.pending.append(tx)  

        return tx  

    def reserved_inputs(self):  
        return {  
            (item["tx_id"], item["output_index"])  
            for tx in self.pending  
            for item in tx["inputs"]  
        }  

    def add_transaction(self, tx):  
        valid, reason = gen_validate_transaction(  
            tx, self.utxos, self.reserved_inputs()  
        )  

        if not valid:  
            raise ValueError(reason)  

        self.pending.append(deepcopy(tx))  
        return tx  

    def add_block(self, wallet):  
        previous = self.chain[-1]
        index = len(self.chain)  

        validator = choose_validator(previous.hash, index, self.utxos)  
        private_key = None  

        for account in wallet.values():  
            if account["address"] == validator:  
                private_key = account["private_key"]  
                break  

        if private_key is None:  
            raise ValueError("Validator key is not in this wallet")  

        working_utxos = deepcopy(self.utxos)  
        records = deepcopy(self.pending)  

        confirmed = {  
            tx["outputs"][0]["address"]  
            for block in self.chain  
            for tx in block.records  
            if tx["type"] in ("genesis", "faucet")  
        }  

        for tx in records:  
            if tx["type"] == "faucet":  
                if tx["inputs"] or len(tx["outputs"]) != 1:  
                    raise ValueError("Invalid faucet")  

                output = tx["outputs"][0]  

                if output["amount"] != 100 or output["locked"] is not False:  
                    raise ValueError("Invalid faucet amount or status")  

                if output["address"] in confirmed:  
                    raise ValueError("Duplicate faucet")  

                if tx["id"] != gen_transaction_id(tx):  
                    raise ValueError("Invalid faucet ID")  

                confirmed.add(output["address"])  

            else:  
                valid, reason = gen_validate_transaction(tx, working_utxos)  

                if not valid:  
                    raise ValueError(reason)  

            gen_apply_confirmed(tx, working_utxos)  

        reward = mint_transaction("reward", validator, 10, False)  
        records.append(reward)  

        gen_apply_confirmed(reward, working_utxos)  

        block = Block(index, records, previous.hash, int(time()), validator)  
        block.sign_block(private_key)  

        public_key = tuple(map(int, validator.split(":")))  

        if not verify(block.header(), block.signature, public_key):  
            raise ValueError("Invalid validator signature")  

        self.chain.append(block)
        self.utxos = working_utxos  
        self.pending = []  

        return block

    def is_valid(self):  
        if not self.chain:
            return False

        for i, block in enumerate(self.chain):
            if block.index != i:
                return False

            if block.merkle_root != block.calculate_merkle_root():  
                return False

            if block.hash != block.calculate_hash():  
                return False

            if i == 0:
                if block.previous_hash != "0" * 64:
                    return False

                if block.signature is not None:  
                    return False  

            else:
                if block.previous_hash != self.chain[i - 1].hash:
                    return False

                public_key = tuple(map(int, block.validator.split(":")))  

                if not verify(block.header(), block.signature, public_key):  
                    return False  

        return True


if __name__ == "__main__":  
    wallet = {}  

    for name in ["nurali", "alisher", "darina"]:  
        public_key, private_key = generate_keys()  
        address = f"{public_key[0]}:{public_key[1]}"  

        wallet[name] = {  
            "address": address,  
            "private_key": private_key  
        }  

    nurali = wallet["nurali"]["address"]  
    alisher = wallet["alisher"]["address"]  
    darina = wallet["darina"]["address"]  

    blockchain = Blockchain(nurali)  

    blockchain.queue_account("alisher", alisher)  
    blockchain.queue_account("darina", darina)  

    blockchain.add_block(wallet)  

    alisher_stake = stake(alisher, 30, wallet["alisher"]["private_key"], blockchain.utxos)  
    darina_stake = stake(darina, 20, wallet["darina"]["private_key"], blockchain.utxos)  

    blockchain.add_transaction(alisher_stake)  
    blockchain.add_transaction(darina_stake)  

    blockchain.add_block(wallet)  

    counts = {nurali: 0, alisher: 0, darina: 0}  

    for _ in range(100):  
        block = blockchain.add_block(wallet)  
        counts[block.validator] += 1  

    stakes = get_stakes(blockchain.utxos)  

    print("100-block experiment")  

    for name, account in wallet.items():  
        address = account["address"]  
        print(name, "Stake:", stakes[address], "Blocks:", counts[address])  

    print("Blockchain valid:", blockchain.is_valid())  
    
    for key, output in blockchain.utxos.items():  
        if output["address"] == alisher and output["locked"]:  
            unstake_tx = unstake(  
                alisher,  
                key[0],  
                key[1],  
                wallet["alisher"]["private_key"],  
                blockchain.utxos  
            )  

            blockchain.add_transaction(unstake_tx)  
            break  

    blockchain.add_block(wallet)  

    print("Alisher locked:", get_stakes(blockchain.utxos).get(alisher, 0))

    valid, message, verified_utxos = check_chain(blockchain.chain)
    print(message)
    
    save_chain(blockchain, "experiment_chain.json")  

    saved_blocks = load_blocks("experiment_chain.json")  
    valid, message, _ = check_chain(saved_blocks)  

    print("Saved blockchain:", message)

    run_attacks("experiment_chain.json", wallet)