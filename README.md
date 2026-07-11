# Blockchain Course Code — Smart Contract Programming

A hands-on introduction to writing, deploying, and interacting with Ethereum smart
contracts from Python, using [`web3.py`](https://web3py.readthedocs.io/) and
[`py-solc-x`](https://solcx.readthedocs.io/) (the Python wrapper around the Solidity
compiler `solc`).

You will work with two contracts on two kinds of blockchain:

| Contract | What it teaches | Where you run it |
|----------|-----------------|------------------|
| `SimpleStorage.sol` | store & read a single number on-chain | ganache (local) **and** Sepolia |
| `Aluminum` (`contract/token_v1.sol`) | a full ERC20 token: mint, burn, transfer, allowances | ganache (local) **and** Sepolia |

This README is meant to be read top to bottom the first time. Later, use the table of
contents to jump around.

---

## Table of contents

1. [Background: what is a smart contract?](#1-background-what-is-a-smart-contract)
2. [Two blockchains: ganache vs. Sepolia](#2-two-blockchains-ganache-vs-sepolia)
3. [Setup](#3-setup)
4. [Project structure](#4-project-structure)
5. [The transaction lifecycle (read this once)](#5-the-transaction-lifecycle-read-this-once)
6. [Part 1 — SimpleStorage: deploy & interact](#6-part-1--simplestorage-deploy--interact)
7. [Part 2 — The Aluminum ERC20 token: deploy & interact](#7-part-2--the-aluminum-erc20-token-deploy--interact)
8. [The approve → transferFrom flow explained](#8-the-approve--transferfrom-flow-explained)
9. [Gas, wei, and why the balance buffer matters](#9-gas-wei-and-why-the-balance-buffer-matters)
10. [Troubleshooting](#10-troubleshooting)
11. [A note on the shared keys](#11-a-note-on-the-shared-keys-)
12. [Glossary](#12-glossary)

---

## 1. Background: what is a smart contract?

A **smart contract** is a program that lives *on* a blockchain. Once deployed, its code
and data are stored on every node in the network, and anyone can call its functions.
Ethereum contracts run on the **EVM** (Ethereum Virtual Machine).

A few ideas you need before we start:

- **Account** — an identity on the chain, identified by a 20-byte **address** (like
  `0x386B8ABf...`). An account is controlled by a **private key**. Whoever holds the key
  can sign transactions from that address. *Never share a key that controls real value.*
- **Two ways to talk to a contract:**
  - A **transaction** *changes* the blockchain's state (e.g. storing a number, moving
    tokens). It must be signed, costs **gas** (a fee), and takes time to be mined into a
    block.
  - A **call** just *reads* state (e.g. checking a balance). It runs locally on a node,
    is free, instant, and needs no signature.
- **Gas** — every operation on the EVM costs gas; you pay for gas in ETH. Reads (calls)
  are free; writes (transactions) are not. See [section 9](#9-gas-wei-and-why-the-balance-buffer-matters).
- **Compilation** — Solidity source (`.sol`) is compiled by `solc` into two things:
  - **bytecode** — the machine code the EVM runs (this is what you deploy);
  - **ABI** (Application Binary Interface) — a JSON description of the contract's
    functions, so tools like `web3.py` know how to encode calls to it.

---

## 2. Two blockchains: ganache vs. Sepolia

You will run the same token code on two very different chains. Understanding the
difference is half the course.

### 2a. ganache — a local blockchain simulator

**ganache** is a program that runs an entire Ethereum blockchain *on your own computer*.
It is not connected to any real network — it's a sandbox.

Start it with:

```bash
ganache --deterministic
```

What that gives you:

- A JSON-RPC endpoint at **`http://127.0.0.1:8545`** that `web3.py` connects to.
- **10 pre-funded accounts**, each holding **1000 (fake) ETH**. Because of
  `--deterministic`, the accounts are *always the same* — the same addresses and private
  keys every time. That's why the ganache test can hard-code them:

  | Index | Address | Private key |
  |-------|---------|-------------|
  | 0 | `0x90F8bf6A479f320ead074411a4B0e7944Ea8c9C1` | `0x4f3edf98...15b23b1d` |
  | 1 | `0xFFcf8FDEE72ac11b5c542428B35EEF5769C409f0` | `0x6cbed15c...dd59b2a1` |
  | 2 | `0x22d491Bde2303f2f43325b2108D26f1eAbA1e32b` | `0x6370fd03...07e620c` |
  | 3 | `0xE11BA2b4D45Eaed5996285a24349AA139d1EABBa` | `0x646f1ce2...440a7913` |

  (These keys are public knowledge — they only ever hold fake local ETH.)

- **Instant mining ("instamine")** — every transaction is mined into its own block
  *immediately*. No waiting.
- **Fresh state every run** — when you stop ganache, everything is wiped. Restart and
  you're back to the same 10 accounts with 1000 ETH each and no contracts.

**Use ganache to:** develop and test fast, for free, with no faucets and no waiting.

### 2b. Sepolia — a public Ethereum test network

**Sepolia** is a *real, public* Ethereum network that behaves like Ethereum mainnet in
almost every way — except its ETH has **no monetary value**. It exists so developers can
test on realistic conditions before spending real money on mainnet.

Key differences from ganache:

- **You don't run the network.** Thousands of computers worldwide do. You connect to it
  through an **RPC provider** — a company that runs nodes and lets you send requests over
  HTTPS. This project uses **Infura**; the URL looks like
  `https://sepolia.infura.io/v3/<YOUR-PROJECT-KEY>`. (Alchemy is another popular
  provider. You can get a free key from either.)
- **Real block times.** A new block is produced roughly every **12 seconds**, so a
  transaction takes seconds (not milliseconds) to confirm.
- **You need test ETH for gas.** Get free Sepolia ETH from a **faucet**, e.g. the
  [Google Cloud Web3 faucet](https://cloud.google.com/application/web3/faucet/ethereum/sepolia)
  or [sepoliafaucet.com](https://sepoliafaucet.com). Send it to the address whose private
  key you'll use.
- **Everything is permanent and public.** Every transaction and contract you create is
  visible forever on the block explorer **[sepolia.etherscan.io](https://sepolia.etherscan.io)**.
  Paste any address or transaction hash there to inspect it.
- **Chain ID `11155111`.** (ganache defaults to `1337`.) The chain ID is part of a signed
  transaction so it can't be replayed on another network.
- **Load-balanced reads.** Because your provider runs many nodes behind one URL, a read
  issued *immediately* after a write can hit a node that is a block behind and return
  slightly stale data. This is real and we handle it — see [section 10](#10-troubleshooting).

**Use Sepolia to:** see how your contract behaves on a genuine network before mainnet.

### 2c. Quick comparison

| | ganache | Sepolia |
|--|---------|---------|
| Location | your laptop | public internet |
| Cost | free (fake ETH) | free test ETH from a faucet |
| Speed | instant | ~12s per block |
| Accounts | 10 fixed, pre-funded | you supply funded keys |
| Persistence | wiped on restart | permanent |
| Explorer | none | sepolia.etherscan.io |
| Connect via | `http://127.0.0.1:8545` | Infura/Alchemy RPC URL |
| Chain ID | `1337` | `11155111` |

---

## 3. Setup

### Requirements

- **Python 3.10, 3.11, or 3.12.** Do **not** use Python 3.13 or 3.14 — the pinned
  dependencies (via `web3 6.x`) don't ship prebuilt wheels for those versions yet, so
  `pip install` will fail trying to build them from source. Check with `python3 --version`.
- **Node.js + ganache** (for the local examples): `npm install -g ganache`
- **Internet on the first run** — `py-solc-x` downloads the Solidity compiler once and
  caches it under `~/.solcx/`. (This repo already points it at the maintained mirror
  `binaries.soliditylang.org`, so the download works out of the box.)

### Install

```bash
# 1. Clone
git clone https://github.com/Mengzhon001/Blockchain_course_code.git
cd Blockchain_course_code

# 2. Create and activate a virtual environment with Python 3.10-3.12
python3.10 -m venv venv          # or python3.11 / python3.12
source venv/bin/activate         # Windows: venv\Scripts\activate
python --version                 # confirm it says 3.10 / 3.11 / 3.12

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Configuration

Nothing to configure — this repo already ships a `.env` with shared **TESTNET** keys for
the course, so the Sepolia examples run immediately. See [section 11](#11-a-note-on-the-shared-keys-).

---

## 4. Project structure

```
Blockchain_course_code/
├── SimpleStorage.sol                # Part 1: a minimal "store one number" contract
├── test_SimpleStorage_ganache.py    # deploy + interact with SimpleStorage on LOCAL ganache
├── test_SimpleStorage_sepolia.py    # deploy + interact with SimpleStorage on SEPOLIA
│
├── contract/
│   └── token_v1.sol                 # Part 2: the "Aluminum" ERC20 token contract
├── modules/
│   ├── contract_deployer.py         # ContractDeployer: compile & deploy any contract
│   ├── token_api.py                 # AluminumToken: a Python wrapper to call the token
│   └── config.py                    # constants (RPC URLs, well-known addresses)
│
├── test_token_ganache.py            # deploy + test the token on LOCAL ganache
├── test_token_sepolia.py            # deploy + test the token on SEPOLIA
│
├── .env                             # shared testnet private keys (course only)
└── requirements.txt
```

`.json` files that appear under `contract/` (e.g. `token_v1.json`) are compiler output —
they're regenerated automatically when you run the scripts.

---

## 5. The transaction lifecycle (read this once)

Every *write* to the chain in this project follows the same three steps. Understanding
them makes all the code readable.

```
  build  ─────────►  sign  ─────────►  send & wait
  ─────              ────              ───────────
  Describe the       Encrypt it with   Broadcast the signed bytes; the network
  transaction:       your PRIVATE KEY  mines it into a block. We then wait for
  which function,    so the network    the "receipt" to confirm it succeeded
  args, from, nonce, can verify YOU    (receipt.status == 1).
  gas, gasPrice.     authorized it.
```

In `web3.py` this looks like:

```python
# 1. BUILD — encode the function call into a transaction dict
txn = contract.functions.store(15).build_transaction({
    'from': my_address,
    'nonce': w3.eth.get_transaction_count(my_address),  # anti-replay counter
    'gas': 300_000,                                      # max gas you'll allow
    'gasPrice': w3.to_wei(10, 'gwei'),                   # price per gas unit
})

# 2. SIGN — with the private key (this proves you authorized it)
signed = w3.eth.account.sign_transaction(txn, private_key=PRIVATE_KEY)

# 3. SEND & WAIT — broadcast, then wait until it's mined
tx_hash  = w3.eth.send_raw_transaction(signed.rawTransaction)
receipt  = w3.eth.wait_for_transaction_receipt(tx_hash)   # blocks until mined
assert receipt.status == 1                                # 1 = success, 0 = reverted
```

- **`nonce`** is a per-account counter (0, 1, 2, …) that orders your transactions and
  prevents replay. Each transaction from an account must use the next unused nonce.
- Reading state (a **call**) skips all of this — no signing, no gas, no waiting:
  ```python
  value = contract.functions.retrieve().call()   # just returns the number
  ```

That single distinction — **`.build_transaction(...)` + sign + send** for writes vs.
**`.call()`** for reads — is the core of the whole course.

---

## 6. Part 1 — SimpleStorage: deploy & interact

### 6a. The contract

`SimpleStorage.sol` (compiled with Solidity 0.6.0):

```solidity
pragma solidity >=0.6.0;

contract SimpleStorage {
    uint256 public favoriteNumber;                 // stored on-chain; `public`
                                                   // auto-creates a getter
    function store(uint256 _favoriteNumber) public {
        favoriteNumber = _favoriteNumber;          // WRITE  -> a transaction
    }

    function retrieve() public view returns (uint256) {
        return favoriteNumber;                      // READ  -> a call (view = no writes)
    }
}
```

Things to notice:

- `favoriteNumber` is a **state variable** — it lives on the blockchain permanently.
- Marking it `public` makes the compiler generate a free getter function also called
  `favoriteNumber()`.
- `store(...)` **changes state**, so calling it is a **transaction** (costs gas).
- `retrieve()` is marked **`view`** — it promises not to change state, so it's a free
  **call**. (`pure` would mean it doesn't even read state, e.g. pure math.)
- Data location words you'll meet later: **storage** = persists on-chain; **memory** =
  temporary, only during a function call.

### 6b. Deploy & interact — both scripts

There are two scripts that do the **same** round trip; only the *network* differs:

1. **Compile** `SimpleStorage.sol` with `solc 0.6.0`, producing bytecode + ABI.
2. **Connect** to the chain and set the right `chain_id`.
3. **Deploy** — build a transaction from the contract's *constructor*, sign it, send it,
   and read the new contract's address from the receipt.
4. **Interact**:
   - `retrieve().call()` → reads the current number (free — a *call*).
   - `store(15)` → built, signed, sent as a *transaction* (changes state).
   - `retrieve().call()` again → now returns `15`.

**On ganache** (`test_SimpleStorage_ganache.py`) — fast and free. Start the chain in
terminal 1, run the script in terminal 2 (venv active):

```bash
ganache --deterministic                    # terminal 1
python test_SimpleStorage_ganache.py       # terminal 2
```

It connects to `http://127.0.0.1:8545` (chain id `1337`) and deploys with the account
behind `PRIVATE_KEY` in `.env` — which is ganache's deterministic account 0, already
funded with fake ETH. Expected output:

```
contract deployed!
0        # retrieve() before store()
15       # retrieve() after store(15)
```

**On Sepolia** (`test_SimpleStorage_sepolia.py`) — the real testnet. Just run it:

```bash
python test_SimpleStorage_sepolia.py
```

It connects through Infura (chain id `11155111`) and deploys with `PRIVATE_KEY_SEPOLIA`,
which must hold a little Sepolia ETH. Same `0` → `15` result, but each transaction takes
~12s. Afterwards, paste the printed contract address into
[sepolia.etherscan.io](https://sepolia.etherscan.io) to see it live on the network.

> The Sepolia RPC URL / Infura key is set inside `test_SimpleStorage_sepolia.py` — edit it
> to use your own Infura or Alchemy key.

---

## 7. Part 2 — The Aluminum ERC20 token: deploy & interact

### 7a. What is ERC20?

**ERC20** is the standard interface every fungible token on Ethereum implements (USDC,
DAI, etc.). It guarantees a token exposes these functions, among others:

| Function | Kind | Meaning |
|----------|------|---------|
| `totalSupply()` | read | how many tokens exist |
| `balanceOf(owner)` | read | an account's token balance |
| `transfer(to, amount)` | write | move *your own* tokens to `to` |
| `approve(spender, amount)` | write | let `spender` move up to `amount` of *your* tokens |
| `allowance(owner, spender)` | read | how much `spender` may still move for `owner` |
| `transferFrom(from, to, amount)` | write | `spender` moves `from`'s tokens (uses the allowance) |

**Decimals.** Like ETH, ERC20 tokens use integer "base units." The Aluminum token has
**18 decimals**, so **1 whole ALM = 10¹⁸ base units**. All the amounts in the code (e.g.
`1_000_000`) are *base units* — tiny fractions of one token — which keeps the test numbers
easy to reason about.

### 7b. The Aluminum contract (`contract/token_v1.sol`)

```solidity
contract Aluminum is ERC20, Ownable {
    address public admin;

    constructor(string memory _name, string memory _symbol,
                uint256 _initialSupply, address _admin)
        ERC20(_name, _symbol) Ownable(msg.sender)
    {
        admin = _admin;
        _mint(msg.sender, _initialSupply * 10 ** decimals()); // deployer gets initial supply
    }

    modifier onlyAdmin() { require(msg.sender == admin, "Caller is not the admin"); _; }

    function mint(address to, uint256 amount)   external onlyAdmin { _mint(to, amount); }
    function burn(address from, uint256 amount) external onlyAdmin { _burn(from, amount); }
    function updateAdmin(address newAdmin)      external onlyOwner { admin = newAdmin; }
}
```

- It **inherits** all the standard ERC20 behavior (`transfer`, `approve`, `transferFrom`,
  `balanceOf`, `allowance`, …) from OpenZeppelin — you only see the *custom* parts here.
- **Two privileged roles:**
  - **owner** (from `Ownable`, set to the deployer) — can call `updateAdmin`.
  - **admin** (a plain state variable) — can `mint` and `burn`. The `onlyAdmin` modifier
    enforces this.
  - In the examples the deployer is *both* owner and admin.
- The constructor mints `_initialSupply * 10**18` tokens to whoever deploys it.

### 7c. The Python helpers

Two small classes wrap the boilerplate so the tests read cleanly:

**`ContractDeployer`** (`modules/contract_deployer.py`) — compiles and deploys a contract:

```python
deployer = ContractDeployer(web3_instance=w3, private_key=A_KEY,
                            target_contract_file='token_v1', target_contract_name='Aluminum')
deployer.target_contract_compile()                       # .sol -> bytecode + ABI (token_v1.json)
deployer.target_contract_deploy(["Aluminum","ALM",0,admin],  # run the constructor
                                gas_limit=3_000_000, gas_price=10)
addr = deployer.target_contract.address                  # the deployed address
```

**`AluminumToken`** (`modules/token_api.py`) — one handle to call the token. **The private
key you give it decides who signs** every transaction:

```python
token = AluminumToken(web3_instance=w3, private_key=SOME_KEY,
                      aluminum_contract_abi=abi, aluminum_contract_deployed_bytecode=code,
                      gas_price=10, gas_limit=300_000)
token.import_token_contract(addr)                        # point it at a deployed contract
```

Its methods map one-to-one to the contract:

| Method | Kind | Who may call it |
|--------|------|-----------------|
| `token.mint(to, amount)` | write | admin only |
| `token.burn(from, amount)` | write | admin only |
| `token.transfer(to, amount)` | write | anyone (moves the caller's tokens) |
| `token.approve(spender, amount)` | write | anyone (grants an allowance on caller's tokens) |
| `token.transfer_from(from, to, amount)` | write | the approved spender |
| `token.balance_of(address)` | read | anyone |
| `token.allowance(owner, spender)` | read | anyone |
| `token.update_admin(new_admin)` | write | owner only |

Under the hood every write does exactly the build → sign → send flow from
[section 5](#5-the-transaction-lifecycle-read-this-once); every read is a `.call()`.

### 7d. Run it on ganache (`test_token_ganache.py`)

This is the fast, free way to test. In **terminal 1**, start the local chain:

```bash
ganache --deterministic
```

In **terminal 2** (venv activated):

```bash
python test_token_ganache.py
```

What the script does, using the fixed ganache accounts:

1. Account 0 (deployer = admin) **compiles and deploys** Aluminum.
2. It **mints then burns** tokens for account 1 (a quick `mint`/`balanceOf`/`burn` demo).
3. The **allowance flow**: account 0 mints to **A** (acct 1); **A approves B** (acct 2);
   **B calls `transferFrom`** to move A's tokens to a **third address** (acct 3); the
   script asserts the resulting balances and remaining allowance.

Expected tail:

```
[approve/transferFrom] Account A balance:        750000
[approve/transferFrom] Third address balance:    250000
[approve/transferFrom] Remaining allowance A->B: 150000
[approve/transferFrom] All assertions passed.
```

### 7e. Run it on Sepolia (`test_token_sepolia.py`)

Same test, on the real testnet. The two signing accounts come from `.env`:

- **A** = `PRIVATE_KEY_SEPOLIA` — deploys, is admin/owner, approves.
- **B** = `PRIVATE_KEY_SEPOLIA_2` — the spender that calls `transferFrom`.
- **third address** = the `THIRD_ADDRESS` constant near the top of the file (change it to
  anything valid; it just receives tokens).

Both A and B need a little Sepolia ETH for gas. Run it:

```bash
python test_token_sepolia.py
```

It deploys a **fresh** contract, then runs mint → burn → approve → transferFrom, waiting
for each transaction to be mined. Expect it to take **~2–3 minutes** and print a real
contract address at the end that you can open on Etherscan. Example run:

```
[mint]  Account A balance: 1000000
[burn]  Account A balance: 900000
[approve] Allowance A -> B: 400000
[transferFrom] Account A balance:        650000
[transferFrom] Third address balance:    250000
[transferFrom] Remaining allowance A->B: 150000
All checks passed. Contract on Sepolia: 0x....
```

**Two things this file does that the ganache version doesn't need**, because Sepolia is a
real network:

- **Smaller gas limits** (`300_000` for token ops, `3_000_000` for deploy) so each account
  only needs a tiny ETH buffer — see [section 9](#9-gas-wei-and-why-the-balance-buffer-matters).
- **`wait_until(...)`** after each write: instead of trusting the first read, it polls
  until the read reflects the confirmed on-chain state. This defeats the load-balanced-RPC
  staleness described in [section 10](#10-troubleshooting). On ganache you never see this
  because it's a single local node that mines instantly.

---

## 8. The approve → transferFrom flow explained

This is the most important ERC20 concept in the course, so here it is in full.

Sometimes you want to authorize *another account or contract* to move your tokens for you
(this is how decentralized exchanges, staking contracts, etc. work). ERC20 does this in
**two steps with two different signers**:

```
   Account A (owner)                         Account B (spender)
   ─────────────────                         ───────────────────
   1. approve(B, 400000)   ───────────────►  allowance[A][B] = 400000
      (A signs)                              "B may move up to 400000 of A's tokens"

                                             2. transferFrom(A, third, 250000)
                                                (B signs)
                                                ├─ moves 250000 from A to `third`
                                                └─ allowance[A][B] -= 250000  → 150000
```

- **Step 1 is signed by A.** A grants B an *allowance*. A's own balance doesn't change
  yet — it's just permission.
- **Step 2 is signed by B.** B spends part of that allowance, moving A's tokens to a third
  party. A's balance drops, the recipient's rises, and the remaining allowance shrinks.

That's exactly why the test creates **two** `AluminumToken` handles:

```python
token_a = AluminumToken(private_key=A_KEY, ...)   # signs A's approve
token_b = AluminumToken(private_key=B_KEY, ...)   # signs B's transferFrom
...
token_a.approve(B_address, 400000)                        # A authorizes B
token_b.transfer_from(A_address, third_address, 250000)   # B moves A's tokens
```

The handle's **private key = the signer**. If you tried to call `transfer_from` with A's
key, or `approve` from B, it would be the wrong account and the logic wouldn't work.

---

## 9. Gas, wei, and why the balance buffer matters

**Units.** ETH is measured in tiny integers:

- `1 ETH = 10⁹ gwei = 10¹⁸ wei`
- `web3.py` helpers: `w3.to_wei(10, 'gwei')`, `w3.from_wei(bal, 'ether')`.

**A transaction's fee** is `gas_used × gas_price`:

- **gas limit** — the *maximum* gas you allow the transaction to consume. Unused gas is
  refunded, so setting it higher than needed only affects the up-front check below.
- **gas price** — how much you pay per unit of gas (here in gwei). It must beat the
  network's current base fee to get mined. Sepolia is usually ~2–3 gwei; the scripts use
  10 gwei for a safe margin.

**The balance buffer gotcha.** Before a node will even accept a transaction, the sender
must hold at least `gas_limit × gas_price` (plus any ETH being sent). This is a *reserve*,
not the actual cost — you only pay for gas actually used. But it means:

> With the old hard-coded `gas_limit = 10_000_000` at 10 gwei, every transaction required
> the sender to hold **0.1 ETH** up front, even though the real cost is a fraction of a
> cent.

That's fine on ganache (1000 fake ETH) but wasteful on a testnet where you scrape ETH from
faucets. So `AluminumToken` and `ContractDeployer` now take a **`gas_limit`** parameter
(default still `10_000_000` so the ganache test is unchanged), and `test_token_sepolia.py`
passes small, realistic limits — dropping the required buffer to well under 0.01 ETH.

---

## 10. Troubleshooting

**`pip install` fails building `pyunormalize` / `ckzg` / `cytoolz`**
You're on Python 3.13 or 3.14. Recreate the venv with 3.10–3.12:
`rm -rf venv && python3.10 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`.

**`ConnectionError` / `Failed to resolve 'solc-bin.ethereum.org'` when compiling**
That old compiler host is retired. This repo repoints `py-solc-x` to
`https://binaries.soliditylang.org` (in the `test_SimpleStorage_*.py` scripts and
`modules/contract_deployer.py`), so pull the latest code. The compiler downloads once,
then is cached in `~/.solcx/`.

**`Could not connect` / connection refused on the ganache tests**
ganache isn't running. Start `ganache --deterministic` in another terminal first.

**`insufficient funds for gas * price + value` on Sepolia**
The sending account is out of test ETH (or below the balance buffer). Top it up from a
[faucet](https://cloud.google.com/application/web3/faucet/ethereum/sepolia).

**`nonce too low` on Sepolia**
A previous transaction from that account is still pending, or two processes are sending at
once. Wait for pending transactions to confirm and re-run.

**A balance/allowance reads the *old* value right after a transaction (Sepolia only)**
This is the load-balanced-RPC race: the read hit a node one block behind. The transaction
*did* succeed on-chain. `test_token_sepolia.py` handles it with `wait_until(...)`, which
polls until the read reflects the confirmed state. If you write your own script against a
public RPC, do the same instead of trusting the first read.

---

## 11. A note on the shared keys ⚠️

The `.env` in this repo contains **shared TESTNET keys for the course only**. They hold no
real value and are committed on purpose so everyone can run the examples immediately.

**Never send real funds to these accounts, never use them on mainnet, and never reuse them
for anything outside this course.** When you build something real, generate your own keys
and keep `.env` out of git.

---

## 12. Glossary

- **ABI** — JSON description of a contract's functions; lets tools encode calls.
- **bytecode** — compiled EVM machine code; what you deploy.
- **call** — a free, instant, read-only query of contract state (no signature, no gas).
- **transaction** — a signed, gas-paying state change; must be mined into a block.
- **gas / gas limit / gas price** — the fee mechanism; see [section 9](#9-gas-wei-and-why-the-balance-buffer-matters).
- **nonce** — per-account counter ordering transactions and preventing replay.
- **wei / gwei / ether** — ETH units: `1 ether = 10⁹ gwei = 10¹⁸ wei`.
- **decimals** — an ERC20's base-unit scale; Aluminum uses 18 (`1 ALM = 10¹⁸ units`).
- **allowance** — how many of an owner's tokens a spender may move (`approve` + `transferFrom`).
- **admin / owner** — the token's two privileged roles (mint/burn vs. updateAdmin).
- **faucet** — a service that hands out free testnet ETH.
- **RPC provider** — a service (Infura, Alchemy) that runs nodes you connect to over HTTPS.
- **receipt** — the record returned once a transaction is mined; `status == 1` means success.
