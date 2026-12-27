# Blockchain Assignment 1

## Description
A simple blockchain implementation in Python.

## Features
- SHA-256 hash function
- Merkle Tree
- Proof of Work
- Blockchain validation
- Tampering detection
- Console interface

## Project Structure
- hash_function.py - SHA-256
- merkle_tree.py - Merkle Tree
- block.py - Block structure and mining
- blockchain.py - Blockchain and validation
- main.py - Console menu

## How to Run
python3 main.py

## Author
Darina Akhmetova

# Blockchain Assignment 1

## Description
A simple blockchain implementation in Python.

## Features
- SHA-256 hash function
- Merkle Tree
- Proof of Work
- Blockchain validation
- Tampering detection
- Console interface

## Project Structure
- hash_function.py - SHA-256
- merkle_tree.py - Merkle Tree
- block.py - Block structure and mining
- blockchain.py - Blockchain and validation
- main.py - Console menu

## How to Run
python3 main.py

## Author
Darina Akhmetova

## AI Assistance
AI was used for code suggestions, explanations, and debugging.


# Blockchain Technologies 1 - Assignment 2

Author: Darina Akhmetova

## Description

This project extends Assignment 1 with RSA encryption,
digital signatures, accounts, wallets, UTXO transactions,
and Proof of Stake.

## Features

- RSA encryption with a 512-bit modulus
- Miller-Rabin primality test
- Digital signatures using SHA-256
- Accounts and wallets
- UTXO transaction model
- Stake and unstake operations
- Proof of Stake validator selection
- Blockchain verification
- Attack detection
- Console client and block explorer

## How to run

python3 main.py

To open two clients, use the same blockchain file:

python3 main.py demo_chain.json demo_wallet.json

## Proof of Stake experiment

python3 blockchain.py

## Unit tests

python3 -m unittest test_blockchain_generated.py -v

## Limitations

Private keys are stored locally in a separate wallet file.
The clients support sequential operations on a shared file,
not simultaneous writes.

## AI Assistance

I used ChatGPT for hints, explanations, and code suggestions during the development process.