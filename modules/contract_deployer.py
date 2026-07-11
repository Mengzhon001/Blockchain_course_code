import json

from web3 import Web3

from .config import Config

from web3 import Web3
from solcx import compile_standard, install_solc
import solcx.install

# py-solc-x 2.0.3 downloads compilers from solc-bin.ethereum.org, which has been
# retired and no longer resolves -- install_solc() would fail with a DNS/ConnectionError.
# Repoint it at the maintained official Solidity mirror so downloads work on any machine.
solcx.install.BINARY_DOWNLOAD_BASE = "https://binaries.soliditylang.org/{}-amd64/{}"

install_solc('0.8.24')


class ContractDeployer:

    def __init__(
            self,
            web3_instance: Web3,
            private_key,
            target_contract_file: str,
            target_contract_name: str,
    ) -> None:
        self.web3_instance = web3_instance

        self.private_key = private_key
        self.account = self.web3_instance.eth.account.from_key(private_key)

        self.target_contract_file = target_contract_file
        self.target_contract_name = target_contract_name
        self.target_contract = None

    # ----------------------------------------- bot contract compile and deploy --------------------------------- #

    def target_contract_compile(self):
        with open(f"{Config.CONTRACT_DIR}{self.target_contract_file}.sol", 'r') as file:
            simple_storage_file = file.read()

        compile_input = {
            "language": "Solidity",
            "sources": {f'{self.target_contract_file}.sol': {'content': simple_storage_file}},
            "settings": {
                "remappings": [
                    "@uniswap/universal-router=lib/universal-router",
                    "@uniswap/v4-core=lib/v4-core",
                    "@uniswap/v4-periphery=lib/v4-periphery",
                    "@uniswap/permit2=lib/permit2",
                    "@openzeppelin/contracts=lib/openzeppelin-contracts/contracts"
                ],
                "outputSelection": {
                    "*": {
                        "*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]
                    }
                }
            }
        }

        compiled_sol = compile_standard(
            compile_input,
            solc_version="0.8.24",
            allow_paths=["contracts", "lib"],
            # import_remappings=compile_input["settings"]["remappings"]
        )

        with open(f"{Config.CONTRACT_DIR}{self.target_contract_file}.json", 'w') as file:
            json.dump(compiled_sol, file)

    def target_contract_deploy(self, constructor_args: list, gas_limit: int = 10_000_000, gas_price: int = 10):

        # Load compiled JSON
        with open(f"{Config.CONTRACT_DIR}{self.target_contract_file}.json", 'r') as file:
            compiled_sol = json.load(file)

        # Extract bytecode and ABI
        contract_key = f'{self.target_contract_file}.sol'
        contract_name = self.target_contract_name
        bot_bytecode = compiled_sol['contracts'][contract_key][contract_name]['evm']['bytecode']['object']
        bot_abi = compiled_sol['contracts'][contract_key][contract_name]['abi']
        bot_contract = self.web3_instance.eth.contract(abi=bot_abi, bytecode=bot_bytecode)

        # Build transaction with dynamic constructor arguments
        transaction = bot_contract.constructor(*constructor_args).build_transaction({
            'from': self.account.address,
            'nonce': self.web3_instance.eth.get_transaction_count(self.account.address),
            'gas': gas_limit,
            'gasPrice': Web3.to_wei(gas_price, 'gwei'),
        })

        # Sign and send
        signed_txn = self.web3_instance.eth.account.sign_transaction(transaction, private_key=self.private_key)
        tx_hash = self.web3_instance.eth.send_raw_transaction(signed_txn.rawTransaction)
        tx_receipt = self.web3_instance.eth.wait_for_transaction_receipt(tx_hash)

        print('contract deployed!')
        print(f'Contract deployed at address: {tx_receipt.contractAddress}')
        self.target_contract_instance(tx_receipt.contractAddress)

    def target_contract_instance(self, addr):
        ### setup the bot contract
        with open(f"{Config.CONTRACT_DIR}{self.target_contract_file}.json", 'r') as file:
            compiled_sol = json.load(file)

        bot_abi = compiled_sol['contracts'][f'{self.target_contract_file}.sol'][self.target_contract_name]['abi']
        self.target_contract = self.web3_instance.eth.contract(address=addr, abi=bot_abi)
        print(f'Target contract at {addr} instance created!')

    def target_contract_compile_deployedBytecode(self):
        with open(f"{Config.CONTRACT_DIR}{self.target_contract_file}.sol", 'r') as file:
            simple_storage_file = file.read()

        compile_input = {
            "language": "Solidity",
            "sources": {f'{self.target_contract_file}.sol': {'content': simple_storage_file}},
            "settings": {
                "remappings": [
                    "@uniswap/universal-router=lib/universal-router",
                    "@uniswap/v4-core=lib/v4-core",
                    "@uniswap/v4-periphery=lib/v4-periphery",
                    "@uniswap/permit2=lib/permit2",
                    "@openzeppelin/contracts=lib/openzeppelin-contracts/contracts"
                ],
                "outputSelection": {
                    "*": {
                        "*": ["abi", "metadata", "evm.bytecode", 'evm.deployedBytecode']
                    }
                }
            }
        }

        compiled_testContract = compile_standard(
            compile_input,
            solc_version="0.8.24",
            allow_paths=["contracts", "lib"],
        )

        testContract_bytecode = \
        compiled_testContract['contracts'][f'{self.target_contract_file}.sol'][self.target_contract_name]['evm']['deployedBytecode']['object']
        testContract_abi = compiled_testContract['contracts'][f'{self.target_contract_file}.sol'][self.target_contract_name]['abi']
        testContract = {'deployBytecode': testContract_bytecode, 'abi': testContract_abi}

        with open(f"{Config.CONTRACT_DIR}{self.target_contract_file}_deployedCode.json", 'w') as file:
            json.dump(testContract, file)

    def load_deployedBytecode(self):
        '''
        Load the deployedByteCode and abi of the target contract
        :return: (deployedByteCode, abi)
        '''

        with open(f"{Config.CONTRACT_DIR}{self.target_contract_file}_deployedCode.json", 'r') as file:
            testContract = json.load(file)

        testContract_bytecode = testContract['deployBytecode']
        testContract_abi = testContract['abi']

        return testContract_bytecode, testContract_abi

