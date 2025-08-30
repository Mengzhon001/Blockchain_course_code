import os
import json
from typing import Literal, List

from pprint import pprint

from web3 import Web3
from web3.middleware import geth_poa_middleware
from eth_abi import encode

from modules import AluminumToken, ContractDeployer, Config, StorageTokenAPI

'''
ganache-cli --fork --deterministic
'''


web3_instance = Web3(Web3.HTTPProvider('HTTP://127.0.0.1:8545'))
print('Shift to ganache fork!')

private_key = '0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d'
account = web3_instance.eth.account.from_key(private_key)
balance = web3_instance.eth.get_balance(account.address)

# ------------------------------------------ compile and deploy the contract --------------------------------------- #
contract_file = 'storage_token'
contract_name = 'StorageToken'

deployer = ContractDeployer(
    web3_instance=web3_instance,
    private_key=private_key,
    target_contract_file=contract_file,
    target_contract_name=contract_name,
)

def deploy_swaper_contract():

    deployer.target_contract_compile()
    deployer.target_contract_deploy([
        "Storage",
        "STR",
        1_000_000,
        10,
        1
    ])
    return deployer.target_contract.address

deployed_addr = deploy_swaper_contract()


# ------------------ Attach API ------------------
# Load ABI & bytecode from deployer
deployer.target_contract_compile_deployedBytecode()
bytecode, abi = deployer.load_deployedBytecode()

storage_api = StorageTokenAPI(
    web3_instance=web3_instance,
    private_key=private_key,
    storage_token_abi=abi,
    storage_token_bytecode=bytecode,
)

storage_api.import_contract(deployed_addr)
#
# ------------------ Test store() ------------------
print("\n== Testing store() ==")
initial_balance = storage_api.balance_of()
print(f"Owner initial balance: {initial_balance}")


# Store a number (e.g., 42) and receive reward
tx = storage_api.store(42)
print("store() tx:", tx.transactionHash.hex())

after_store_balance = storage_api.balance_of()
print(f"Balance after store (should +10): {after_store_balance}")

stored_value = storage_api.view_stored_number(account.address)
print(f"Stored number for owner: {stored_value}")

# ------------------ Test retrieve() ------------------
print("\n== Testing retrieve() ==")
tx = storage_api.retrieve()
print("retrieve() tx:", tx.transactionHash.hex())

after_retrieve_balance = storage_api.balance_of()
print(f"Balance after retrieve (should -1): {after_retrieve_balance}")

# Confirm number still stored (state doesn't change on view)
stored_value = storage_api.view_stored_number(account.address)
print(f"Still stored number: {stored_value}")
