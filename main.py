import json
from datetime import datetime
import sys
from pathlib import Path  
from blockchain import Blockchain
from encryption import generate_keys  
import wallet as wallet_module  

from storage import save_chain, load_client  
from transactions import gen_transfer  
from pos import stake, unstake, choose_validator  
from verification import check_chain  


def va_footer():  
    print("View: assistant")  


def va_menu():  
    print("\n--- BLOCKCHAIN MENU ---")  
    print("1. Create account")  
    print("2. Show accounts")  
    print("3. Send coins")  
    print("4. Stake")  
    print("5. Unstake")  
    print("6. Create block")
    print("7. Show block")
    print("8. Search transaction")
    print("10. Account history")
    print("9. Verify blockchain")  
    print("0. Exit")
    va_footer()  


def va_find_address(bc, name):  
    for address, account_name in bc.accounts.items():  
        if account_name == name:  
            return address  

    raise ValueError("Account not found")  


def va_find_key(wallet, address):  
    for account in wallet.values():  
        if account["address"] == address:  
            return account["private_key"]  

    raise ValueError("Private key not found")  


def va_show_accounts(bc):  
    for address, name in bc.accounts.items():  
        available, locked = wallet_module.get_balance(address, bc.utxos.values())  

        print(name, "| Available:", available, "| Locked:", locked)  
        print("Address:", address[:12] + "..." + address[-8:])  

def va_show_block(bc):  
    print("Available blocks:", len(bc.chain))  
    index = int(input("Block number: "))  

    if not 0 <= index < len(bc.chain):  
        raise ValueError("Block not found")  

    block = bc.chain[index]  

    print("Block number:", block.index)  
    print("Time:", datetime.fromtimestamp(block.timestamp))  
    print("Hash:", block.hash)  
    print("Previous hash:", block.previous_hash)  
    print("Merkle root:", block.merkle_root)  
    print("Validator:", bc.accounts.get(block.validator, "Genesis"))  
    print("Transactions:")  
    print(json.dumps(block.records, indent=4))  


def va_search_transaction(bc):  
    tx_id = input("Transaction ID: ").strip()  

    for block in bc.chain:  
        for tx in block.records:  
            if tx["id"] == tx_id:  
                print("Status: Confirmed")  
                print("Block:", block.index)  
                print(json.dumps(tx, indent=4))  
                return  

    for tx in bc.pending:  
        if tx["id"] == tx_id:  
            print("Status: Waiting")  
            print("Block: Not confirmed")  
            print(json.dumps(tx, indent=4))  
            return  

    print("Transaction not found")  


def va_account_history(bc):  
    name = input("Account name: ")  
    address = va_find_address(bc, name)  

    known_outputs = {}  

    print("Transaction history:", name)  

    for block in bc.chain:  
        for tx in block.records:  
            sent = 0  
            received = 0  

            for item in tx["inputs"]:  
                key = (item["tx_id"], item["output_index"])  
                previous = known_outputs.get(key)  

                if previous and previous["address"] == address:  
                    sent += previous["amount"]  

            for i, output in enumerate(tx["outputs"]):  
                known_outputs[(tx["id"], i)] = output  

                if output["address"] == address:  
                    received += output["amount"]  

            if sent or received:  
                print("Block:", block.index, "| Type:", tx["type"], "| Net:", received - sent)  

def main():
    filename = Path(sys.argv[1] if len(sys.argv) > 1 else "chain_a2.json")  

    wallet_module.wallet_file = Path(sys.argv[2] if len(sys.argv) > 2 else "wallet.json")  

    if not filename.exists():  
        wallet = wallet_module.load_wallet()  

        if "Victor" not in wallet:  
            public, private = generate_keys()  
            address = f"{public[0]}:{public[1]}"  

            wallet["Victor"] = {  
                "address": address,  
                "private_key": private  
            }  

            wallet_module.save_wallet(wallet)  

        bc = Blockchain(wallet["Victor"]["address"])  
        save_chain(bc, filename)  

    while True:
        va_menu()  
        choice = input("Choose: ")

        if choice == "0":
            break

        try:  
            bc = load_client(filename, Blockchain)  
            wallet = wallet_module.load_wallet()  
            changed = False  

            available_utxos = {  
                key: output for key, output in bc.utxos.items()  
                if key not in bc.reserved_inputs()  
            }  

            if choice == "1":  
                name = input("Account name: ")  
                address = wallet_module.create_account(name)  

                if address is not None:  
                    wallet = wallet_module.load_wallet()  
                    name = next(n for n, a in wallet.items() if a["address"] == address)  

                    bc.queue_account(name, address)  
                    changed = True  
                    print("Account created. Faucet waiting.")  

            elif choice == "2":  
                va_show_accounts(bc)  

            elif choice == "3":  
                sender = va_find_address(bc, input("Sender: "))  
                receiver = va_find_address(bc, input("Receiver: "))  
                amount = int(input("Amount: "))  

                tx = gen_transfer(sender, receiver, amount, va_find_key(wallet, sender), available_utxos)  

                bc.add_transaction(tx)  
                changed = True  
                print("Transaction waiting:", tx["id"])  

            elif choice == "4":  
                address = va_find_address(bc, input("Account: "))  
                amount = int(input("Stake amount: "))  

                tx = stake(address, amount, va_find_key(wallet, address), available_utxos)  

                bc.add_transaction(tx)  
                changed = True  
                print("Stake waiting")  

            elif choice == "5":  
                address = va_find_address(bc, input("Account: "))  

                locked = [key for key, output in available_utxos.items() if output["address"] == address and output["locked"]]  

                if not locked:  
                    raise ValueError("No locked coins")  

                for i, key in enumerate(locked, 1):  
                    print(i, available_utxos[key]["amount"])  

                selected = int(input("Select locked output: "))  

                if not 1 <= selected <= len(locked):  
                    raise ValueError("Invalid selection")  

                key = locked[selected - 1]  

                tx = unstake(address, key[0], key[1], va_find_key(wallet, address), available_utxos)  

                bc.add_transaction(tx)  
                changed = True  
                print("Unstake waiting")  

            elif choice == "6":  
                validator = choose_validator(bc.chain[-1].hash, len(bc.chain), bc.utxos)  
                print("Validator:", bc.accounts.get(validator, validator))  

                block = bc.add_block(wallet)  
                changed = True  
                print("Block created:", block.index)  
                
            elif choice == "7":  
                va_show_block(bc)  

            elif choice == "8":  
                va_search_transaction(bc)  

            elif choice == "10":  
                va_account_history(bc)  

            elif choice == "9":  
                valid, message, _ = check_chain(bc.chain)  
                print(message)  

            else:  
                print("Invalid choice")  

            if changed:  
                save_chain(bc, filename)  

        except (ValueError, KeyError, TypeError) as error:  
            print("Error:", error)  

        va_footer()  


if __name__ == "__main__":  
    main()  