// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Voting {
    address public admin;

    struct VoteSession {
        bytes32 refHash;
        address[3] voters;
        mapping(address => bool) hasVoted;
        mapping(address => bool) vote;
        uint8 voteCount;
        bool finalized;
        bool[3] voteResult;
    }

    struct VoteRecord {
        bytes32 refHash;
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
    event VotersSelected(bytes32 indexed refHash, address[3] voters);
    event VoteCast(bytes32 indexed refHash, address voter, bool vote);
    event VoteFinalized(bytes32 indexed refHash, bool passed, bool[3] votes);

    constructor(address _admin) {
        require(_admin != address(0), "Invalid admin");
        admin = _admin;
    }

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin");
        _;
    }

    modifier onlyVoter(bytes32 refHash) {
        require(sessionExists[refHash], "Invalid session");
        require(isVoter(refHash, msg.sender), "Not a voter");
        _;
    }

    // ----------------- Admin Controls ------------------

    function updateAdmin(address newAdmin) external onlyAdmin {
        require(newAdmin != address(0), "Invalid new admin");
        emit AdminUpdated(admin, newAdmin);
        admin = newAdmin;
    }

    function add_candidate(address candidate) external onlyAdmin {
        require(candidate != address(0), "Invalid candidate");
        require(!isCandidate[candidate], "Candidate exists");
        isCandidate[candidate] = true;
        candidates.push(candidate);
        emit CandidateAdded(candidate);
    }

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

    // --------------- Voting Logic --------------------

    function start_random_voting(bytes32 _refHash) external onlyAdmin {
        require(!sessionExists[_refHash], "Session exists");
        require(candidates.length >= 3, "Not enough candidates");

        uint seed = uint(keccak256(abi.encodePacked(block.timestamp, blockhash(block.number - 1))));
        address[3] memory selected;
        uint selectedCount = 0;
        uint attempts = 0;

        while (selectedCount < 3 && attempts < 30) {
            uint idx = uint(keccak256(abi.encodePacked(seed, attempts))) % candidates.length;
            address candidate = candidates[idx];

            bool alreadyChosen = false;
            for (uint j = 0; j < selectedCount; j++) {
                if (selected[j] == candidate) {
                    alreadyChosen = true;
                    break;
                }
            }

            if (!alreadyChosen && isCandidate[candidate]) {
                selected[selectedCount] = candidate;
                selectedCount++;
            }

            attempts++;
        }

        require(selectedCount == 3, "Failed to select 3 voters");

        VoteSession storage vs = sessions[_refHash];
        vs.refHash = _refHash;
        vs.voters = selected;
        vs.finalized = false;
        sessionExists[_refHash] = true;

        emit VotersSelected(_refHash, selected);
    }

    function user_vote(bytes32 refHash, bool _vote) external onlyVoter(refHash) {
        VoteSession storage vs = sessions[refHash];
        require(!vs.finalized, "Voting finalized");
        require(!vs.hasVoted[msg.sender], "Already voted");

        vs.hasVoted[msg.sender] = true;
        vs.vote[msg.sender] = _vote;
        vs.voteCount++;

        emit VoteCast(refHash, msg.sender, _vote);

        if (vs.voteCount == 3) {
            _finalizeVoting(refHash);
        }
    }

    function _finalizeVoting(bytes32 refHash) internal {
        VoteSession storage vs = sessions[refHash];
        bool[3] memory result;
        bool allYes = true;

        for (uint i = 0; i < 3; i++) {
            address voter = vs.voters[i];
            bool voteVal = vs.vote[voter];
            result[i] = voteVal;
            vs.voteResult[i] = voteVal;
            if (!voteVal) allYes = false;
        }

        vs.finalized = true;

        voteResults[refHash] = VoteRecord({
            refHash: refHash,
            voters: vs.voters,
            votes: result,
            passed: allYes
        });

        emit VoteFinalized(refHash, allYes, result);
    }

    // ----------------- Helper Views ------------------

    function getCandidateList() external view returns (address[] memory) {
        return candidates;
    }

    function isVoter(bytes32 refHash, address user) public view returns (bool) {
        VoteSession storage vs = sessions[refHash];
        for (uint i = 0; i < 3; i++) {
            if (vs.voters[i] == user) return true;
        }
        return false;
    }

    function getVoters(bytes32 refHash) external view returns (address[3] memory) {
        require(sessionExists[refHash], "Invalid session");
        return sessions[refHash].voters;
    }

    function getVoteResult(bytes32 refHash) external view returns (
        address[3] memory voters,
        bool[3] memory votes,
        bool passed
    ) {
        require(sessionExists[refHash], "No such session");
        VoteRecord storage record = voteResults[refHash];
        return (record.voters, record.votes, record.passed);
    }

    function hasSession(bytes32 refHash) external view returns (bool) {
        return sessionExists[refHash];
    }

}

