// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title EnrollmentAuth - Registro básico de usuarios autenticados por wallet
contract EnrollmentAuth {
    mapping(address => bool) public isEnrolled;

    /// @notice Evento para auditoría on-chain
    event Enrolled(address indexed user);

    /// @notice Registro de un nuevo usuario (solo se puede hacer una vez)
    function enroll() external {
        require(!isEnrolled[msg.sender], "Ya estas registrado");
        isEnrolled[msg.sender] = true;
        emit Enrolled(msg.sender);
    }

    /// @notice Verifica si la wallet está registrada
    function checkEnrollment(address user) external view returns (bool) {
        return isEnrolled[user];
    }
}

