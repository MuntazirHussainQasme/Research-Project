// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface ITellor {
    function getNewValueByTimestamp(uint256 _requestId, uint256 _timestamp) external view returns (bool, bytes memory);
}

contract BonqPriceFeed {
    ITellor public tellor;
    uint256 public requestId;

    constructor(address _tellor, uint256 _requestId) {
        tellor = ITellor(_tellor);
        requestId = _requestId;
    }

    // VULNERABILITY: 
    // Directly fetches and trusts the oracle value without checking for manipulation, 
    // historical variance, or TWAP bounds, allowing flash price distortion.
    function getPrice(uint256 timestamp) external view returns (uint256) {
        (bool success, bytes memory data) = tellor.getNewValueByTimestamp(requestId, timestamp);
        require(success, "Oracle query failed");
        return abi.decode(data, (uint256));
    }
}