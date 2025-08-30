// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title StorageToken
 * @dev Simple ERC20 token integrated with a storage mechanism:
 * - store: user saves a number and receives reward tokens
 * - retrieve: user pays fee tokens to read their stored number
 */
contract StorageToken is ERC20, Ownable {
    // Mapping to store each user's number
    mapping(address => uint256) private _storedNumbers;

    // Tokens rewarded for storing, and fee charged for retrieval
    uint256 public rewardAmount;
    uint256 public retrieveFee;

    event NumberStored(address indexed user, uint256 number);
    event NumberRetrieved(address indexed user, uint256 number);
    event RewardAndFeeUpdated(uint256 newReward, uint256 newFee);

    /**
     * @param name_ Token name
     * @param symbol_ Token symbol
     * @param initialSupply_ Initial token supply minted to owner
     * @param reward_ Tokens minted when storing a number
     * @param fee_ Tokens burned when retrieving a number
     */
    constructor(
        string memory name_,
        string memory symbol_,
        uint256 initialSupply_,
        uint256 reward_,
        uint256 fee_
    ) ERC20(name_, symbol_) Ownable(msg.sender) {
        _mint(msg.sender, initialSupply_);
        rewardAmount = reward_;
        retrieveFee = fee_;
    }

    /**
     * @dev Store a number and receive reward tokens.
     */
    function store(uint256 number) external {
        _storedNumbers[msg.sender] = number;
        _mint(msg.sender, rewardAmount);
        emit NumberStored(msg.sender, number);
    }

    /**
     * @dev Retrieve stored number, burning fee tokens.
     * @return The stored number for the caller
     */
    function retrieve() external returns (uint256) {
        require(balanceOf(msg.sender) >= retrieveFee, "Insufficient tokens to retrieve");
        _burn(msg.sender, retrieveFee);

        uint256 number = _storedNumbers[msg.sender];
        emit NumberRetrieved(msg.sender, number);
        return number;
    }

    /**
     * @dev Owner can adjust reward and fee amounts.
     */
    function updateRewardAndFee(uint256 newReward, uint256 newFee) external onlyOwner {
        rewardAmount = newReward;
        retrieveFee = newFee;
        emit RewardAndFeeUpdated(newReward, newFee);
    }

    /**
     * @dev View stored number without changing state (no fee).
     * Useful for off-chain reads or gasless calls.
     */
    function viewStoredNumber(address user) external view returns (uint256) {
        return _storedNumbers[user];
    }
}

