from blockchain import Blockchain

def main():
    bc = Blockchain()

    while True:
        print("\n1. Add block")
        print("2. Show blockchain")
        print("3. Validate blockchain")
        print("0. Exit")

        choice = input("Choose: ")
        if choice=="1":
            records=input("Enter transactions: ").split(",")
            bc.add_block(records)
        elif choice=="2":
            for block in bc.chain:
                print(block.index, block.records, block.hash)
        elif choice=="3":
            print(bc.is_valid())
        elif choice=="0":
            break
main()