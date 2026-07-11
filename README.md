# Blockchain Course Code

Sample code for the smart-contract programming course: compiling, deploying, and
interacting with Solidity contracts (a `SimpleStorage` example and an ERC20 token)
using `web3.py` and `py-solc-x`.

## Requirements

- **Python 3.10, 3.11, or 3.12.** Do **not** use Python 3.13 or 3.14 — the pinned
  dependencies (via `web3 6.x`) do not yet ship wheels for those versions and
  `pip install` will fail while trying to build them from source.
  Check your version with `python3 --version`.
- **Node.js + ganache** (only for the local token tests):
  `npm install -g ganache`
- Internet access on the **first run** — `py-solc-x` downloads the Solidity
  compiler (`solc`) once and caches it under `~/.solcx/`.

## Setup

```bash
# 1. Clone
git clone https://github.com/Mengzhon001/Blockchain_course_code.git
cd Blockchain_course_code

# 2. Create and activate a virtual environment with Python 3.10-3.12
python3.10 -m venv venv          # or python3.11 / python3.12
source venv/bin/activate         # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Nothing to configure -- this repo already ships a .env with shared
#    TESTNET keys for the course, so the examples run out of the box.
```

## Running the examples

### Local ERC20 token test (`test_token.py`)

Deploys the `Aluminum` ERC20 token to a local ganache chain and exercises
`mint` / `burn` / `transfer` and the **approve → transferFrom** allowance flow.

In one terminal, start a local chain:

```bash
ganache --deterministic
```

In another (with the venv activated):

```bash
python test_token.py
```

Expected tail of the output:

```
Account A balance:        750000
Third address balance:    250000
Remaining allowance A->B: 150000
[approve/transferFrom] All assertions passed.
```

### Testnet deploy (`deployTest.py`)

Compiles `SimpleStorage.sol` and deploys it to the **Sepolia** testnet via Infura.
This one **broadcasts real testnet transactions**. The included `.env` already
provides a funded `PRIVATE_KEY_SEPOLIA`, so it runs as-is. If the shared account
runs low on Sepolia ETH, top it up from a public faucet — or drop in your own key.
The RPC endpoint (an Infura URL) is set in `deployTest.py`; swap in your own
Infura project key if you prefer.

```bash
python deployTest.py
```

## Note on keys ⚠️

The `.env` in this repo contains **shared TESTNET keys for the course only**.
They hold no real value and are committed on purpose so everyone can run the
examples immediately. **Never send real funds to these accounts, never use them
on mainnet, and never reuse them for anything outside this course.**
