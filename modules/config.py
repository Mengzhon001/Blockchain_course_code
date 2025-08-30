from web3 import Web3
from web3.middleware import geth_poa_middleware

class Config:

    PRIVATE_KEY_GANACHE = '0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d'
    PRIVATE_KEY_MAINNET = '0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d'

    TEST_ACCOUNT_SIMULATE = '0x8c19E9AD4D2c3db1a0966b1b91DE325274E233cf' # account address for eth.call simulation

    ABI_DIR = 'contract_abi/'
    CONTRACT_DIR = 'contract/'

    FAKE_TEST_CONTRACT_ADDRESS = Web3.to_checksum_address('0x6969696969696969696969696969696969696969')

    WETH_ADDR = Web3.to_checksum_address('0x4200000000000000000000000000000000000006')
    USDC_ADDR = Web3.to_checksum_address('0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913')
    WBTC_ADDR = Web3.to_checksum_address('0x0555E30da8f98308EdB960aa94C0Db47230d2B9c')

    UNIVERSAL_ROUTER_ADDRESS = Web3.to_checksum_address('0x6fF5693b99212Da76ad316178A184AB56D299b43')
    POOL_MANAGER_ADDRESS = Web3.to_checksum_address('0x498581fF718922c3f8e6A244956aF099B2652b2b')
    PERMIT2_ADDRESS = Web3.to_checksum_address('0x000000000022D473030F116dDEE9F6B43aC78BA3')


web3_instance_ganache = Web3(Web3.HTTPProvider('HTTP://127.0.0.1:8545'))