import json
from web3 import Web3

class StorageTokenAPI:
    def __init__(
        self,
        web3_instance: Web3,
        private_key: str,
        storage_token_abi: list,
        storage_token_bytecode: str = None,
        gas_price_gwei: int = 1
    ):
        self.w3 = web3_instance
        self.private_key = private_key
        self.account = self.w3.eth.account.from_key(private_key)
        self.gas_price = Web3.to_wei(gas_price_gwei, 'gwei')

        self.abi = storage_token_abi
        self.bytecode = storage_token_bytecode
        self.contract = None

    def import_contract(self, deployed_address: str):
        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(deployed_address),
            abi=self.abi
        )


    def store(self, number: int):
        txn = self.contract.functions.store(number).build_transaction(
            self._build_txn_params()
        )
        return self._send_txn(txn)

    def retrieve(self):
        txn = self.contract.functions.retrieve().build_transaction(
            self._build_txn_params()
        )
        return self._send_txn(txn)

    def view_stored_number(self, user_address: str = None) -> int:
        target = Web3.to_checksum_address(user_address) if user_address else self.account.address
        return self.contract.functions.viewStoredNumber(target).call()

    def update_reward_and_fee(self, new_reward: int, new_fee: int):
        txn = self.contract.functions.updateRewardAndFee(
            new_reward,
            new_fee
        ).build_transaction(self._build_txn_params())
        return self._send_txn(txn)

    def balance_of(self, address: str = None) -> int:
        target = Web3.to_checksum_address(address) if address else Web3.to_checksum_address(self.account.address)
        return self.contract.functions.balanceOf(target).call()

    def _build_txn_params(self, override: dict = None) -> dict:
        params = {
            'from': self.account.address,
            'nonce': self.w3.eth.get_transaction_count(self.account.address, 'pending'),
            'gas': 300_000,
            'gasPrice': self.gas_price
        }
        if override:
            params.update(override)
        return params

    def _send_txn(self, txn: dict):
        signed = self.w3.eth.account.sign_transaction(txn, private_key=self.private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed.rawTransaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        if receipt.status == 1:
            print(f"✅ Success: {tx_hash.hex()}")
        else:
            print(f"❌ Failed: {tx_hash.hex()}")
        return receipt
