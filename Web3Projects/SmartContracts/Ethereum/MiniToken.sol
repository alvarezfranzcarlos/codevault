// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract MiniToken {
    string public name = "MiniToken";
    string public symbol = "MINI";
    uint8 public decimals = 18;
    uint256 public totalSupply = 1000000 * (10 ** uint256(decimals));

    mapping(address => uint256) public balanceOf;

    constructor() {
        // Al desplegar el contrato, el creador recibe todos los tokens
        balanceOf[msg.sender] = totalSupply;
    }

    function transfer(address _to, uint256 _value) public returns (bool success) {
        require(balanceOf[msg.sender] >= _value, "No hay suficiente balance");
        balanceOf[msg.sender] -= _value;
        balanceOf[_to] += _value;
        return true;
    }
}

