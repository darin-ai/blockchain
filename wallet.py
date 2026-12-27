import json  
from pathlib import Path  
from encryption import generate_keys  

wallet_file = Path("wallet.json")  


def load_wallet():  
    if not wallet_file.exists():  
        return {}  

    with open(wallet_file, "r") as file:  
        return json.load(file)  


def save_wallet(wallet):  
    with open(wallet_file, "w") as file:  
        json.dump(wallet, file, indent=4)  


def create_account(name):  
    name += ""  
    wallet = load_wallet()  

    if name in wallet:  
        print("Account already exists")  
        return None  

    public_key, private_key = generate_keys()  

    n, e = public_key  
    address = f"{n}:{e}"  

    wallet[name] = {  
        "address": address,  
        "private_key": private_key  
    }  

    save_wallet(wallet)  

    return address  


def get_balance(address, utxos):  
    available = 0  
    locked = 0  

    for output in utxos:  
        if output["address"] == address:  
            if output["locked"]:  
                locked += output["amount"]  
            else:  
                available += output["amount"]  

    return available, locked  


if __name__ == "__main__":  
    name = input("Enter account name: ")  
    address = create_account(name)  

    if address is not None:  
        print("Account created successfully")  
        print("Address:", address)  