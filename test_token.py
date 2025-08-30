from web3 import Web3

from modules import AluminumToken, ContractDeployer

'''
ganache-cli --fork --deterministic
'''



web3_instance = Web3(Web3.HTTPProvider('HTTP://127.0.0.1:8545'))
print('Shift to ganache fork!')

private_key = '0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d'
account = web3_instance.eth.account.from_key(private_key)
balance = web3_instance.eth.get_balance(account.address)

# ------------------------------------------ compile and deploy the contract --------------------------------------- #
contract_file = 'token_v1'
contract_name = 'Aluminum'

deployer = ContractDeployer(
    web3_instance=web3_instance,
    private_key=private_key,
    target_contract_file=contract_file,
    target_contract_name=contract_name,
)

def deploy_swaper_contract():

    deployer.target_contract_compile()
    deployer.target_contract_deploy([
        "Aluminum",
        "ALM",
        1_000_000,
        account.address
    ])
    return deployer.target_contract.address

deployed_addr = deploy_swaper_contract()


# ------------------------------------------------------ token test ------------------------------------------------ #
deployer.target_contract_compile_deployedBytecode()
testContract_bytecode, testContract_abi = deployer.load_deployedBytecode()

token = AluminumToken(
    web3_instance=web3_instance,
    private_key=private_key,
    aluminum_contract_abi=testContract_abi,
    aluminum_contract_deployed_bytecode=testContract_bytecode,
)

user_account = Web3.to_checksum_address('0xFFcf8FDEE72ac11b5c542428B35EEF5769C409f0')

token.import_token_contract(deployed_addr)

token.mint(user_account, 1234568)
balance = token.balance_of(user_account)
print(f"Recipient balance: {balance}")

token.burn(user_account, 1234568)
balance = token.balance_of(user_account)
print(f"Recipient balance: {balance}")