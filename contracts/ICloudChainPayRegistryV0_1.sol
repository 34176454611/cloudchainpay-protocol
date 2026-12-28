// SPDX-License-Identifier: LicenseRef-CloudChainPay-Pending
// Draft interface only. Replace the LicenseRef after the repository license is selected.
pragma solidity ^0.8.24;

/// @notice Draft interface only. It does not verify transfers on external payment chains.
/// @dev Function signatures and storage semantics are provisional and require security review.
interface ICloudChainPayRegistryV0_1 {
    enum PaymentStatus {
        NONE, REGISTERED, EXPIRED, CANCELLED, SUPERSEDED, INVALIDATED, SETTLED // SETTLED means claim recorded, not VERIFIED
    }

    enum ClaimStatus {
        NONE, CLAIMED, INVALIDATED
    }

    struct PaymentOptionCommitment {
        bytes32 optionIdHash;
        bytes32 chainRefHash;
        bytes32 assetRefHash;
        bytes32 recipientCommitment;
        bytes32 bindingProfileHash;
        bytes32 finalityProfileHash;
        bytes32 optionCommitmentHash;
    }

    struct PaymentRegistrationInput {
        bytes32 paymentIdHash;
        bytes32 intentHash;
        bytes32 merchantIdHash;
        bytes32 orderReferenceHash;
        bytes32 replacesPaymentIdHash;
        bytes32 optionsCommitment;
        uint64 expiresAt;
        PaymentOptionCommitment[] options;
    }

    struct PaymentRegistrationView {
        bytes32 intentHash;
        bytes32 merchantIdHash;
        bytes32 orderReferenceHash;
        bytes32 replacesPaymentIdHash;
        bytes32 optionsCommitment;
        uint64 registeredAt;
        uint64 expiresAt;
        uint32 authorityEpoch;
        PaymentStatus status;
        uint32 optionCount;
    }

    struct SettlementClaimView {
        bytes32 intentHash;
        bytes32 optionIdHash;
        bytes32 transferLocatorHash;
        address claimant;
        uint32 authorityEpoch;
        ClaimStatus status;
        bytes32 reasonCodeHash;
    }

    event MerchantAuthorityRegistered(
        bytes32 indexed merchantIdHash,
        address indexed authority,
        uint32 authorityEpoch,
        bytes32 identityRecordHash
    );

    event MerchantAuthorityRotated(
        bytes32 indexed merchantIdHash,
        address indexed previousAuthority,
        address indexed newAuthority,
        uint32 newAuthorityEpoch,
        bytes32 identityRecordHash
    );

    event MerchantAuthorityRevoked(
        bytes32 indexed merchantIdHash,
        address indexed previousAuthority,
        uint32 authorityEpoch,
        bytes32 reasonCodeHash
    );

    /// @notice Emitted when a chain-scoped CP-RC-1 recipient commitment is first reserved.
    event PaymentRecipientReserved(
        bytes32 indexed recipientCommitment,
        bytes32 indexed paymentIdHash
    );

    event PaymentRegistered(
        bytes32 indexed paymentIdHash,
        bytes32 indexed merchantIdHash,
        bytes32 intentHash,
        bytes32 optionsCommitment,
        uint64 expiresAt,
        uint32 authorityEpoch
    );

    event PaymentExpired(bytes32 indexed paymentIdHash);
    event PaymentCancelled(bytes32 indexed paymentIdHash, bytes32 reasonCodeHash);
    event PaymentSuperseded(bytes32 indexed previousPaymentIdHash, bytes32 indexed replacementPaymentIdHash);
    event PaymentInvalidated(bytes32 indexed paymentIdHash, bytes32 reasonCodeHash);

    event PaymentIntentReplacementLinked(
        bytes32 indexed previousPaymentIdHash,
        bytes32 indexed replacementPaymentIdHash,
        bytes32 indexed merchantIdHash,
        bytes32 orderReferenceHash,
        bytes32 replacementReasonCodeHash,
        PaymentStatus previousRegistrationState
    );

    event SettlementClaimed(
        bytes32 indexed paymentIdHash,
        bytes32 indexed transferLocatorHash,
        bytes32 optionIdHash,
        address indexed claimant,
        uint32 authorityEpoch
    );

    event SettlementClaimInvalidated(
        bytes32 indexed paymentIdHash,
        bytes32 indexed transferLocatorHash,
        bytes32 reasonCodeHash
    );

    function protocolVersion() external view returns (string memory);
    function registrySchemaVersion() external view returns (uint32);
    function registryNamespaceId() external view returns (bytes32);

    function registerMerchant(bytes32 merchantIdHash, bytes32 identityRecordHash) external;
    function rotateMerchantAuthority(
        bytes32 merchantIdHash, address newAuthority, bytes32 identityRecordHash
    ) external;
    function revokeMerchantAuthority(bytes32 merchantIdHash, bytes32 reasonCodeHash) external;

    function registerPayment(PaymentRegistrationInput calldata input) external;

    /// @notice Permissionless state transition after the exclusive expiresAt cutoff.
    function expirePayment(bytes32 paymentIdHash) external;
    function cancelPayment(bytes32 paymentIdHash, bytes32 reasonCodeHash) external;
    function invalidatePaymentRegistration(bytes32 paymentIdHash, bytes32 reasonCodeHash) external;

    /// @notice Atomically registers replacementInput and appends the replacement link.
    function replacePayment(
        bytes32 previousPaymentIdHash,
        PaymentRegistrationInput calldata replacementInput,
        bytes32 replacementReasonCodeHash
    ) external;

    function claimSettlement(
        bytes32 paymentIdHash,
        bytes32 intentHash,
        bytes32 optionIdHash,
        bytes32 transferLocatorHash
    ) external;

    function invalidateSettlementClaim(bytes32 paymentIdHash, bytes32 reasonCodeHash) external;

    function getPaymentRegistration(
        bytes32 paymentIdHash
    ) external view returns (PaymentRegistrationView memory);

    function getSettlementClaim(
        bytes32 paymentIdHash
    ) external view returns (SettlementClaimView memory);

    function getRecipientReservationOwner(
        bytes32 recipientCommitment
    ) external view returns (bytes32 paymentIdHash);

    function getTransferLocatorOwner(
        bytes32 transferLocatorHash
    ) external view returns (bytes32 paymentIdHash);

    function getMerchantAuthority(
        bytes32 merchantIdHash
    ) external view returns (address authority, uint32 authorityEpoch, bool active);
}
