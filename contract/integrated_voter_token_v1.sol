// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";

contract AluminumVoting is ERC20 {
    address public admin;

    struct VoteSession {
        bytes32 refHash;
        address submitter;
        address[3] voters;
        mapping(address => bool) hasVoted;
        mapping(address => bool) vote;
        uint8 voteCount;
        bool finalized;
    }

    struct VoteRecord {
        bytes32 refHash;
        address submitter;
        address[3] voters;
        bool[3] votes;
        bool passed;
    }

    address[] public candidates;
    mapping(address => bool) public isCandidate;

    mapping(bytes32 => VoteSession) private sessions;
    mapping(bytes32 => bool) public sessionExists;
    mapping(bytes32 => VoteRecord) public voteResults;

    event AdminUpdated(address oldAdmin, address newAdmin);
    event CandidateAdded(address candidate);
    event CandidateRemoved(address candidate);
    event VotersSelected(bytes32 indexed refHash, address[3] voters, address submitter);
    event VoteCast(bytes32 indexed refHash, address voter, bool vote);
    event VoteFinalized(bytes32 indexed refHash, bool passed, bool[3] votes);

    /// @notice Initialize token with no supply, set admin
    constructor(
        string memory name,
        string memory symbol,
        address _admin
    ) ERC20(name, symbol) {
        require(_admin != address(0), "Invalid admin");
        admin = _admin;
    }

    /// @notice Restrict to admin
    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin");
        _;
    }

    /// @notice Restrict to selected voters
    modifier onlyVoter(bytes32 refHash) {
        require(sessionExists[refHash], "Invalid session");
        bool valid;
        VoteSession storage vs = sessions[refHash];
        for (uint i = 0; i < 3; i++) {
            if (vs.voters[i] == msg.sender) {
                valid = true;
                break;
            }
        }
        require(valid, "Not a voter");
        _;
    }

    // ----------------- Admin Controls ------------------

    /// @notice Change the admin address
    function updateAdmin(address newAdmin) external onlyAdmin {
        require(newAdmin != address(0), "Invalid new admin");
        emit AdminUpdated(admin, newAdmin);
        admin = newAdmin;
    }

    /// @notice Add a candidate to the pool
    function add_candidate(address candidate) external onlyAdmin {
        require(candidate != address(0), "Invalid candidate");
        require(!isCandidate[candidate], "Candidate exists");
        isCandidate[candidate] = true;
        candidates.push(candidate);
        emit CandidateAdded(candidate);
    }

    /// @notice Remove a candidate from the pool
    function delete_candidate(address candidate) external onlyAdmin {
        require(isCandidate[candidate], "Not a candidate");
        isCandidate[candidate] = false;
        for (uint i = 0; i < candidates.length; i++) {
            if (candidates[i] == candidate) {
                candidates[i] = candidates[candidates.length - 1];
                candidates.pop();
                emit CandidateRemoved(candidate);
                return;
            }
        }
    }

    // ------------------ Voting Setup -------------------

    /// @notice Start a voting session by selecting 3 random candidates
    function start_random_voting(bytes32 refHash, address submitter) external onlyAdmin {
        require(!sessionExists[refHash], "Session exists");
        require(candidates.length >= 3, "Not enough candidates");
        require(submitter != address(0), "Invalid submitter");

        uint seed = uint(keccak256(abi.encodePacked(block.timestamp, blockhash(block.number - 1))));
        address[3] memory selected;
        uint count;
        uint attempts;

        while (count < 3 && attempts < 30) {
            uint idx = uint(keccak256(abi.encodePacked(seed, attempts))) % candidates.length;
            address c = candidates[idx];
            bool dup;
            for (uint j = 0; j < count; j++) {
                if (selected[j] == c) {
                    dup = true;
                    break;
                }
            }
            if (!dup) {
                selected[count++] = c;
            }
            attempts++;
        }
        require(count == 3, "Failed to select voters");

        VoteSession storage vs = sessions[refHash];
        vs.refHash = refHash;
        vs.submitter = submitter;
        vs.voters = selected;
        vs.finalized = false;
        sessionExists[refHash] = true;

        emit VotersSelected(refHash, selected, submitter);
    }

    // --------------------- Voting -----------------------

    /// @notice Cast your vote (yes=true, no=false)
    function user_vote(bytes32 refHash, bool choice) external onlyVoter(refHash) {
        VoteSession storage vs = sessions[refHash];
        require(!vs.finalized, "Voting finalized");
        require(!vs.hasVoted[msg.sender], "Already voted");

        vs.hasVoted[msg.sender] = true;
        vs.vote[msg.sender] = choice;
        vs.voteCount++;
        emit VoteCast(refHash, msg.sender, choice);

        if (vs.voteCount == 3) {
            _finalizeVoting(refHash);
        }
    }

    /// @dev When all votes in a session are in, record the outcome and mint tokens on unanimous yes
    function _finalizeVoting(bytes32 refHash) internal {
        VoteSession storage vs = sessions[refHash];
        bool allYes = true;
        bool[3] memory results;

        for (uint i = 0; i < 3; i++) {
            results[i] = vs.vote[vs.voters[i]];
            if (!results[i]) {
                allYes = false;
            }
        }

        vs.finalized = true;
        voteResults[refHash] = VoteRecord({
            refHash: vs.refHash,
            submitter: vs.submitter,
            voters: vs.voters,
            votes: results,
            passed: allYes
        });

        emit VoteFinalized(refHash, allYes, results);

        if (allYes) {
            // Mint distribution: 1 token per voter, 5 to submitter, 2 to admin
            for (uint i = 0; i < 3; i++) {
                _mint(vs.voters[i], 1 * 10 ** decimals());
            }
            _mint(vs.submitter, 5 * 10 ** decimals());
            _mint(admin, 2 * 10 ** decimals());
        }
    }

    // --------------------- Views ------------------------

    /// @notice Get the full candidate list
    function viewCandidateList() external view returns (address[] memory) {
        return candidates;
    }

    /// @notice See the three voters of a session
    function getVoters(bytes32 refHash) external view returns (address[3] memory) {
        require(sessionExists[refHash], "Invalid session");
        return sessions[refHash].voters;
    }

    /// @notice Check if a certain address amounts to one of the voters of a session
    function isVoter(bytes32 refHash, address user) public view returns (bool) {
        VoteSession storage vs = sessions[refHash];
        for (uint i = 0; i < 3; i++) {
            if (vs.voters[i] == user) return true;
        }
        return false;
    }

    /// @notice Read the result of a session (voters, their votes, pass/fail)
    function getVoteResult(bytes32 refHash) external view returns (
        address[3] memory voters,
        bool[3] memory votes,
        bool passed
    ) {
        require(sessionExists[refHash], "No such session");
        VoteRecord storage rec = voteResults[refHash];
        return (rec.voters, rec.votes, rec.passed);
    }

    /// @notice Check if a certain voting session exist (using refHash)
    function hasSession(bytes32 refHash) external view returns (bool) {
        return sessionExists[refHash];
    }
}

