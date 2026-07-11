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


# ------------------------------------- approve / transferFrom test ---------------------------------------------- #
# Account A approves account B for an allowance, then account B (the spender) calls
# transferFrom to move A's tokens to a third address.
#
# Deterministic ganache accounts (ganache-cli --deterministic):
#   account A (owner/approver) -> index 1
#   account B (spender)        -> index 2
#   third address (recipient)  -> index 3
account_a_private_key = '0x6cbed15c793ce57650b9877cf6fa156fbef513c4e6134f022a85b1ffdd59b2a1'
account_b_private_key = '0x6370fd033278c143179d81c5526140625662b8daa446c22ee2d73db3707e620c'

account_a = web3_instance.eth.account.from_key(account_a_private_key)
account_b = web3_instance.eth.account.from_key(account_b_private_key)
third_address = Web3.to_checksum_address('0xE11BA2b4D45Eaed5996285a24349AA139d1EABBa')

# Token handle acting as account A (owner). Its transactions are signed with A's key.
token_a = AluminumToken(
    web3_instance=web3_instance,
    private_key=account_a_private_key,
    aluminum_contract_abi=testContract_abi,
    aluminum_contract_deployed_bytecode=testContract_bytecode,
)
token_a.import_token_contract(deployed_addr)

# Token handle acting as account B (spender). Its transactions are signed with B's key.
token_b = AluminumToken(
    web3_instance=web3_instance,
    private_key=account_b_private_key,
    aluminum_contract_abi=testContract_abi,
    aluminum_contract_deployed_bytecode=testContract_bytecode,
)
token_b.import_token_contract(deployed_addr)

# Give account A a balance to work with (admin/deployer mints).
mint_amount = 1_000_000
token.mint(account_a.address, mint_amount)
print(f"\n[approve/transferFrom] Account A balance after mint: {token.balance_of(account_a.address)}")

# 1) Account A approves account B for an allowance.
allowance_amount = 400_000
token_a.approve(account_b.address, allowance_amount)
print(f"[approve/transferFrom] Allowance A -> B after approve: "
      f"{token.allowance(account_a.address, account_b.address)}")

# 2) Account B moves A's tokens to the third address via transferFrom.
transfer_amount = 250_000
token_b.transfer_from(account_a.address, third_address, transfer_amount)

# 3) Verify the resulting balances and the remaining allowance.
print(f"[approve/transferFrom] Account A balance:        {token.balance_of(account_a.address)}")
print(f"[approve/transferFrom] Third address balance:    {token.balance_of(third_address)}")
print(f"[approve/transferFrom] Remaining allowance A->B: "
      f"{token.allowance(account_a.address, account_b.address)}")

assert token.balance_of(third_address) == transfer_amount
assert token.balance_of(account_a.address) == mint_amount - transfer_amount
assert token.allowance(account_a.address, account_b.address) == allowance_amount - transfer_amount
print("[approve/transferFrom] All assertions passed.")