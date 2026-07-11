"""
Same token tests as test_token_ganache.py, but run on the **Sepolia testnet**
instead of a local ganache chain.

Flow: account A deploys the Aluminum ERC20 and (as admin) mints/burns; then
A approves account B for an allowance, and B -- the spender -- calls transferFrom
to move A's tokens to a third address.

  account A (deployer / admin / owner)  -> PRIVATE_KEY_SEPOLIA      in .env
  account B (spender)                   -> PRIVATE_KEY_SEPOLIA_2    in .env
  third address (recipient)             -> THIRD_ADDRESS below (any valid address)

NOTE: this broadcasts REAL transactions to Sepolia. Each account must hold a little
Sepolia ETH for gas, and the script takes a few minutes (it waits for every tx to be
mined and confirmed). Token amounts below are raw base units (the contract has 18
decimals).

Why the wait_until() helper? On a public, load-balanced RPC (Infura, Alchemy, ...) a
read issued immediately after a tx is mined can be routed to a node that is a block
behind, returning stale state. So instead of reading once, we poll until the read
reflects the confirmed on-chain result.
"""
import os
import time

from dotenv import load_dotenv
from web3 import Web3

from modules import AluminumToken, ContractDeployer

# --------------------------------------- config --------------------------------------- #
# Swap in your own Infura/Alchemy project URL if you prefer.
SEPOLIA_RPC_URL = 'https://sepolia.infura.io/v3/17d4c8bb06384ff4a0b03994a7f259fc'
SEPOLIA_CHAIN_ID = 11155111

# The recipient of the transferFrom. It only receives tokens (no gas needed), so any
# valid address works -- change it to whatever you like.
THIRD_ADDRESS = Web3.to_checksum_address('0xE11BA2b4D45Eaed5996285a24349AA139d1EABBa')

# Gas sizing for a public testnet: a small limit keeps the required balance buffer
# (gas_limit * gas_price) tiny, unlike the 10,000,000 default used on ganache.
TOKEN_GAS_LIMIT = 300_000
DEPLOY_GAS_LIMIT = 3_000_000
GAS_PRICE_GWEI = 10  # comfortably above Sepolia's typical ~2-3 gwei base fee

# Token amounts (raw base units).
mint_amount = 1_000_000
burn_amount = 100_000
allowance_amount = 400_000
transfer_amount = 250_000


def wait_until(read_fn, expected, timeout=180, poll=3, label=""):
    """Poll read_fn() until it returns `expected`, then return it. Retries through
    stale reads / transient RPC errors caused by load-balanced public endpoints.
    Raises AssertionError if `expected` never shows up within `timeout` seconds."""
    deadline = time.time() + timeout
    while True:
        try:
            val = read_fn()
        except Exception as exc:  # transient RPC hiccup from a lagging replica
            val = f"<rpc error: {exc}>"
        if val == expected:
            return val
        if time.time() > deadline:
            raise AssertionError(f"{label}: expected {expected}, got {val} after {timeout}s")
        time.sleep(poll)


# --------------------------------------- setup ---------------------------------------- #
load_dotenv()
account_a_private_key = (os.getenv('PRIVATE_KEY_SEPOLIA') or '').strip()
account_b_private_key = (os.getenv('PRIVATE_KEY_SEPOLIA_2') or '').strip()
if not account_a_private_key or not account_b_private_key:
    raise SystemExit(
        "Missing keys in .env -- need PRIVATE_KEY_SEPOLIA (account A) and "
        "PRIVATE_KEY_SEPOLIA_2 (account B)."
    )

web3_instance = Web3(Web3.HTTPProvider(SEPOLIA_RPC_URL))
if not web3_instance.is_connected():
    raise SystemExit(f"Could not connect to Sepolia RPC: {SEPOLIA_RPC_URL}")
assert web3_instance.eth.chain_id == SEPOLIA_CHAIN_ID, "RPC is not Sepolia!"
print(f"Connected to Sepolia (chain id {web3_instance.eth.chain_id}).")

account_a = web3_instance.eth.account.from_key(account_a_private_key)
account_b = web3_instance.eth.account.from_key(account_b_private_key)
print(f"Account A (deployer/admin): {account_a.address}")
print(f"Account B (spender):        {account_b.address}")
print(f"Third address (recipient):  {THIRD_ADDRESS}")

# --------------------------- compile and deploy the contract -------------------------- #
contract_file = 'token_v1'
contract_name = 'Aluminum'

deployer = ContractDeployer(
    web3_instance=web3_instance,
    private_key=account_a_private_key,
    target_contract_file=contract_file,
    target_contract_name=contract_name,
)


def deploy_token_contract():
    deployer.target_contract_compile()
    deployer.target_contract_deploy(
        [
            "Aluminum",
            "ALM",
            0,                    # start with 0 supply; account A mints below
            account_a.address,    # admin
        ],
        gas_limit=DEPLOY_GAS_LIMIT,
        gas_price=GAS_PRICE_GWEI,
    )
    return deployer.target_contract.address


print("\nDeploying Aluminum to Sepolia (this can take ~15s)...")
deployed_addr = deploy_token_contract()
print(f"Deployed at: {deployed_addr}")

# ------------------------------------ token handles ----------------------------------- #
deployer.target_contract_compile_deployedBytecode()
testContract_bytecode, testContract_abi = deployer.load_deployedBytecode()

# Handle acting as account A (deployer / admin / token owner). Signs with A's key.
token_a = AluminumToken(
    web3_instance=web3_instance,
    private_key=account_a_private_key,
    aluminum_contract_abi=testContract_abi,
    aluminum_contract_deployed_bytecode=testContract_bytecode,
    gas_price=GAS_PRICE_GWEI,
    gas_limit=TOKEN_GAS_LIMIT,
)
token_a.import_token_contract(deployed_addr)

# Handle acting as account B (the spender). Signs with B's key.
token_b = AluminumToken(
    web3_instance=web3_instance,
    private_key=account_b_private_key,
    aluminum_contract_abi=testContract_abi,
    aluminum_contract_deployed_bytecode=testContract_bytecode,
    gas_price=GAS_PRICE_GWEI,
    gas_limit=TOKEN_GAS_LIMIT,
)
token_b.import_token_contract(deployed_addr)

# ------------------------------------- mint / burn ------------------------------------ #
print("\n[mint] A mints tokens to itself...")
token_a.mint(account_a.address, mint_amount)
bal = wait_until(lambda: token_a.balance_of(account_a.address), mint_amount, label="mint balance")
print(f"[mint] Account A balance: {bal}")

print("\n[burn] A burns some of its own tokens...")
token_a.burn(account_a.address, burn_amount)
bal = wait_until(lambda: token_a.balance_of(account_a.address), mint_amount - burn_amount, label="burn balance")
print(f"[burn] Account A balance: {bal}")

# --------------------------------- approve / transferFrom ----------------------------- #
# 1) Account A approves account B for an allowance (signed by A).
print("\n[approve] A approves B for an allowance...")
token_a.approve(account_b.address, allowance_amount)
allow = wait_until(
    lambda: token_a.allowance(account_a.address, account_b.address),
    allowance_amount, label="allowance after approve",
)
print(f"[approve] Allowance A -> B: {allow}")

# 2) Account B moves A's tokens to the third address via transferFrom (signed by B).
print("\n[transferFrom] B moves A's tokens to the third address...")
token_b.transfer_from(account_a.address, THIRD_ADDRESS, transfer_amount)

# 3) Verify the resulting balances and remaining allowance (polling past stale reads).
expected_a = mint_amount - burn_amount - transfer_amount
expected_third = transfer_amount
expected_allowance = allowance_amount - transfer_amount

a_after = wait_until(lambda: token_a.balance_of(account_a.address), expected_a, label="A balance after transferFrom")
third_after = wait_until(lambda: token_a.balance_of(THIRD_ADDRESS), expected_third, label="third balance after transferFrom")
remaining_allowance = wait_until(
    lambda: token_a.allowance(account_a.address, account_b.address),
    expected_allowance, label="remaining allowance",
)
print(f"[transferFrom] Account A balance:        {a_after}")
print(f"[transferFrom] Third address balance:    {third_after}")
print(f"[transferFrom] Remaining allowance A->B: {remaining_allowance}")

print("\nAll checks passed. Contract on Sepolia:", deployed_addr)
