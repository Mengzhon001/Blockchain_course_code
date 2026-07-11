import json
from web3 import Web3

from .config import Config

class AluminumToken:

    def __init__(
        self,
        web3_instance,
        private_key,
        aluminum_contract_abi,
        aluminum_contract_deployed_bytecode,
        gas_price=10,
        gas_limit=10_000_000
    ) -> None:
        self.web3_instance = web3_instance
        self.private_key = private_key
        self.account = self.web3_instance.eth.account.from_key(private_key)
        self.gas_price = gas_price
        self.gas_limit = gas_limit

        self.aluminum_contract_abi = aluminum_contract_abi
        self.aluminum_contract_deployed_bytecode = aluminum_contract_deployed_bytecode
        self.aluminum_contract = None

    def import_token_contract(self, deployed_address):
        self.aluminum_contract = self.web3_instance.eth.contract(
            address=Web3.to_checksum_address(deployed_address),
            abi=self.aluminum_contract_abi
        )

    def mint(self, to_address: str, amount: int):
        transaction = self.aluminum_contract.functions.mint(
            Web3.to_checksum_address(to_address),
            amount
        ).build_transaction(self._build_txn_params())
        self._send_txn(transaction)

    def burn(self, from_address: str, amount: int):
        transaction = self.aluminum_contract.functions.burn(
            Web3.to_checksum_address(from_address),
            amount
        ).build_transaction(self._build_txn_params())
        self._send_txn(transaction)

    def transfer(self, to_address: str, amount: int):
        transaction = self.aluminum_contract.functions.transfer(
            Web3.to_checksum_address(to_address),
            amount
        ).build_transaction(self._build_txn_params())
        self._send_txn(transaction)

    def approve(self, spender_address: str, amount: int):
        # Signed by this instance's account (the token owner); grants `spender_address`
        # permission to spend up to `amount` of the owner's tokens.
        transaction = self.aluminum_contract.functions.approve(
            Web3.to_checksum_address(spender_address),
            amount
        ).build_transaction(self._build_txn_params())
        self._send_txn(transaction)

    def transfer_from(self, from_address: str, to_address: str, amount: int):
        # Signed by this instance's account (the spender); moves `amount` from
        # `from_address` to `to_address`, drawing down the allowance granted to the spender.
        transaction = self.aluminum_contract.functions.transferFrom(
            Web3.to_checksum_address(from_address),
            Web3.to_checksum_address(to_address),
            amount
        ).build_transaction(self._build_txn_params())
        self._send_txn(transaction)

    def balance_of(self, address: str) -> int:
        return self.aluminum_contract.functions.balanceOf(
            Web3.to_checksum_address(address)
        ).call()

    def allowance(self, owner_address: str, spender_address: str) -> int:
        return self.aluminum_contract.functions.allowance(
            Web3.to_checksum_address(owner_address),
            Web3.to_checksum_address(spender_address)
        ).call()

    def update_admin(self, new_admin_address: str):
        transaction = self.aluminum_contract.functions.updateAdmin(
            Web3.to_checksum_address(new_admin_address)
        ).build_transaction(self._build_txn_params())
        self._send_txn(transaction)

    def _send_txn(self, transaction):
        signed_txn = self.web3_instance.eth.account.sign_transaction(transaction, private_key=self.private_key)
        tx_hash = self.web3_instance.eth.send_raw_transaction(signed_txn.rawTransaction)
        tx_receipt = self.web3_instance.eth.wait_for_transaction_receipt(tx_hash)

        if tx_receipt.status == 1:
            print(f"Txn succeeded: {tx_hash.hex()}")
        else:
            print("Transaction failed")
        return tx_receipt

    def _build_txn_params(self):
        return {
            'from': self.account.address,
            'nonce': self.web3_instance.eth.get_transaction_count(self.account.address, "pending"),
            'gas': self.gas_limit,
            'gasPrice': Web3.to_wei(self.gas_price, 'gwei'),
        }
