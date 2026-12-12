// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

/// @notice Educational hackathon MVP. Not audited; do not use with real funds.
contract AgentPayEscrow is ReentrancyGuard {
    enum Status { None, Funded, Released, Refunded }
    struct Deal {
        address buyer;
        address provider;
        address token;
        uint256 amount;
        uint256 maxBudget;
        uint64 expiresAt;
        Status status;
        bytes32 policyHash;
        bytes32 deliveryHash;
    }

    uint256 public nextDealId = 1;
    mapping(uint256 => Deal) public deals;
    mapping(address => uint256) public spentByBuyer;
    mapping(address => uint256) public lifetimeCap;
    mapping(address => mapping(address => bool)) public approvedProvider;

    event ProviderApprovalSet(address indexed buyer, address indexed provider, bool approved);
    event BudgetCapSet(address indexed buyer, uint256 cap);
    event DealFunded(uint256 indexed dealId, address indexed buyer, address indexed provider, address token, uint256 amount, bytes32 policyHash);
    event DeliverySubmitted(uint256 indexed dealId, bytes32 deliveryHash);
    event DealReleased(uint256 indexed dealId, address indexed provider, uint256 amount);
    event DealRefunded(uint256 indexed dealId, address indexed buyer, uint256 amount);

    function setBudgetCap(uint256 cap) external {
        lifetimeCap[msg.sender] = cap;
        emit BudgetCapSet(msg.sender, cap);
    }

    function setProviderApproval(address provider, bool approved) external {
        approvedProvider[msg.sender][provider] = approved;
        emit ProviderApprovalSet(msg.sender, provider, approved);
    }

    function createDeal(address token, address provider, uint256 amount, uint256 maxBudget, uint64 expiresAt, bytes32 policyHash)
        external nonReentrant returns (uint256 dealId)
    {
        require(token != address(0) && provider != address(0), "Invalid address");
        require(provider != msg.sender, "Buyer cannot be provider");
        require(approvedProvider[msg.sender][provider], "Provider not approved");
        require(amount > 0 && amount <= maxBudget, "Budget exceeded");
        require(expiresAt > block.timestamp, "Policy expired");
        uint256 cap = lifetimeCap[msg.sender];
        require(cap == 0 || spentByBuyer[msg.sender] + amount <= cap, "Lifetime cap exceeded");
        require(IERC20(token).transferFrom(msg.sender, address(this), amount), "Token transfer failed");
        dealId = nextDealId++;
        deals[dealId] = Deal(msg.sender, provider, token, amount, maxBudget, expiresAt, Status.Funded, policyHash, bytes32(0));
        spentByBuyer[msg.sender] += amount;
        emit DealFunded(dealId, msg.sender, provider, token, amount, policyHash);
    }

    /// @dev Buyer explicitly attests that the off-chain acceptance criteria passed.
    function submitDelivery(uint256 dealId, bytes32 deliveryHash) external {
        Deal storage d = deals[dealId];
        require(d.status == Status.Funded, "Deal not funded");
        require(msg.sender == d.provider, "Only provider");
        require(deliveryHash != bytes32(0), "Empty delivery proof");
        d.deliveryHash = deliveryHash;
        emit DeliverySubmitted(dealId, deliveryHash);
    }

    function release(uint256 dealId) external nonReentrant {
        Deal storage d = deals[dealId];
        require(d.status == Status.Funded, "Deal not active");
        require(msg.sender == d.buyer, "Only buyer can release");
        require(d.deliveryHash != bytes32(0), "Delivery not submitted");
        d.status = Status.Released;
        require(IERC20(d.token).transfer(d.provider, d.amount), "Release failed");
        emit DealReleased(dealId, d.provider, d.amount);
    }

    function refund(uint256 dealId) external nonReentrant {
        Deal storage d = deals[dealId];
        require(d.status == Status.Funded, "Deal not active");
        require(msg.sender == d.buyer, "Only buyer can refund");
        require(d.deliveryHash == bytes32(0), "Delivery already submitted");
        require(block.timestamp > d.expiresAt, "Deal has not expired");
        d.status = Status.Refunded;
        spentByBuyer[d.buyer] -= d.amount;
        require(IERC20(d.token).transfer(d.buyer, d.amount), "Refund failed");
        emit DealRefunded(dealId, d.buyer, d.amount);
    }
}