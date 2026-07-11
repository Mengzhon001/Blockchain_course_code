'''
ganache-cli --fork --deterministic
'''
from solcx import compile_standard, install_solc
import solcx.install

# py-solc-x 2.0.3 downloads compilers from solc-bin.ethereum.org, which has been
# retired and no longer resolves. Repoint it at the maintained official Solidity mirror
# so install_solc() works on a freshly cloned machine.
solcx.install.BINARY_DOWNLOAD_BASE = "https://binaries.soliditylang.org/{}-amd64/{}"

install_solc('0.6.0') # here we need to install solc, which is a littkle bit different from the video
import json
from web3 import Web3
import os

from dotenv import load_dotenv

load_dotenv() #load the env. file into the script

with open('./SimpleStorage.sol','r') as file:
    simple_storage_file = file.read()
    
# compile our solidity
compiled_sol = compile_standard(
    {
        'language': 'Solidity',
        'sources': {'SimpleStorage.sol':{'content': simple_storage_file}},
        'settings': {
            'outputSelection': {
                "*": {'*': ['abi', 'metadata', 'evm.bytecode', 'evm.sourceMap']}
            }
        }
    },
    solc_version = '0.6.0'
)

with open('compiled_code.json','w') as file:
    json.dump(compiled_sol,file)

# get bytecode (refer to the structure in the json fileto get the location)
bytecode = compiled_sol['contracts']['SimpleStorage.sol']['SimpleStorage']['evm']['bytecode']['object']

# get ABI
abi = compiled_sol['contracts']['SimpleStorage.sol']['SimpleStorage']['abi']

# use Ganache to work as a simulated blockchain and test the code
# for connecting to Ganache
w3 = Web3(Web3.HTTPProvider('HTTP://127.0.0.1:8545'))
chain_id = 1337

private_key = os.getenv('PRIVATE_KEY') # here the private key need to start with 0x

account = w3.eth.account.from_key(private_key)
my_address = account.address
# create the contract on python
SimpleStorage = w3.eth.contract(abi=abi, bytecode = bytecode)

# estimate gas
gas_estimate = SimpleStorage.constructor().estimate_gas({'from': account.address})

# get the latest transaction
nonce = w3.eth.get_transaction_count(my_address)

'''
1. build a transaction
2. sign a transaction
3. send a transaction
'''
# 1. build
transaction = SimpleStorage.constructor().build_transaction({
    'from': account.address,
    'nonce': nonce,
    'gas': gas_estimate,
    'gasPrice': Web3.to_wei('20', 'gwei'),  # Gas price can be adjusted
})
# 2. sign
signed_txn = w3.eth.account.sign_transaction(transaction, private_key = private_key)
# 3. send this signed transaction
tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
print('contract deployed!')
# work with the deployed contract
'''
working with a contract, you always need:
1. contract address
2. contract abi
'''
simple_storage = w3.eth.contract(address=tx_receipt.contractAddress, abi = abi)
'''
The interactions:
1.call: simulate making the call and getting the return value
2.transaction: make some state change
'''
print(simple_storage.functions.retrieve().call()) # you need to indicate whether to call or transact

# create a transaction to interact with the contract
# 1. build
store_transaction = simple_storage.functions.store(15).build_transaction(
    {'chainId': chain_id, 
     'from': my_address,
     'nonce': nonce + 1
     }
)
# 2. sign
signed_store_txn = w3.eth.account.sign_transaction(
    store_transaction,
    private_key = private_key
)
# 3. send
send_store_tx = w3.eth.send_raw_transaction(signed_store_txn.rawTransaction)
tx_receipt = w3.eth.wait_for_transaction_receipt(send_store_tx)

# check the value stored again
print(simple_storage.functions.retrieve().call())

'''
the Next step: operate wthin the Ganache command lines
1. install  Nodejs
2. install yarn
    sudo npm install --global yarn
3. install ganache-cli
    npm install -g ganache
4. start
    ganache
    ganache-cle --deterministic   'start ganache with the same list of public keys and private keys each time'
'''

##################################################
'''
deploy on the real blockchain network or a test network
1. infura (create project and have the corresponding information)
2. input the information fot our contract
'''