// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract Aluminum is ERC20, Ownable {
    address public admin;

    constructor(
        string memory _name,
        string memory _symbol,
        uint256 _initialSupply,
        address _admin
    ) ERC20(_name, _symbol) Ownable(msg.sender) {
        require(_admin != address(0), "Admin cannot be zero address");
        admin = _admin;
        _mint(msg.sender, _initialSupply * 10 ** decimals());
    }

    modifier onlyAdmin() {
        require(msg.sender == admin, "Caller is not the admin");
        _;
    }

    function mint(address to, uint256 amount) external onlyAdmin {
        _mint(to, amount);
    }

    function burn(address from, uint256 amount) external onlyAdmin {
        _burn(from, amount);
    }

    function updateAdmin(address newAdmin) external onlyOwner {
        require(newAdmin != address(0), "New admin cannot be zero address");
        admin = newAdmin;
    }
}

