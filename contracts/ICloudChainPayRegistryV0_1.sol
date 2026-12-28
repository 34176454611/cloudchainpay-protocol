// SPDX-License-Identifier: LicenseRef-CloudChainPay-Pending
// Draft interface only. Replace the LicenseRef after the repository license is selected.
pragma solidity ^0.8.24;

/// @notice Draft Registry interface. It does not verify transfers on external payment chains.
/// @dev Paired with CloudChainPayRegistryV0_1.sol; both remain unaudited draft artifacts.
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
        bytes32 chainProfileHash;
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
        /// @dev CP-OR-1 SHA-256 commitment derived from the signed NFC order_reference.
        bytes32 orderReferenceHash;
        /// @dev Zero for initial registration; previous Payment ID hash for replacePayment.
        bytes32 replacesPaymentIdHash;
        bytes32 optionsCommitment;
        /// @dev Exclusive claim cutoff interpreted using Registry Host block.timestamp.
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
        /// @dev Effective status; REGISTERED at or after expiresAt is reported as EXPIRED.
        PaymentStatus status;
        uint32 optionCount;
    }

    struct ReplacementLinkView {
        bytes32 previousPaymentIdHash;
        bytes32 replacementPaymentIdHash;
        bytes32 merchantIdHash;
        bytes32 orderReferenceHash;
        bytes32 replacementReasonCodeHash;
        PaymentStatus previousRegistrationState;
        uint64 linkBlockNumber;
        uint64 linkBlockTimestamp;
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
        uint64 identityVersion,
        bytes32 identityRecordHash
    );

    event MerchantAuthorityRotated(
        bytes32 indexed merchantIdHash,
        address indexed previousAuthority,
        address indexed newAuthority,
        uint32 newAuthorityEpoch,
        uint64 identityVersion,
        bytes32 identityRecordHash
    );

    event MerchantIdentityRecordUpdated(
        bytes32 indexed merchantIdHash,
        bytes32 previousIdentityRecordHash,
        bytes32 newIdentityRecordHash,
        uint64 identityVersion,
        uint32 authorityEpoch
    );

    event MerchantAuthorityRevoked(
        bytes32 indexed merchantIdHash,
        address indexed previousAuthority,
        uint32 authorityEpoch,
        uint64 identityVersion,
        bytes32 identityRecordHash,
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
        PaymentStatus previousRegistrationState,
        uint64 linkBlockNumber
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
        bytes32 merchantIdHash,
        address newAuthority,
        bytes32 previousIdentityRecordHash,
        bytes32 newIdentityRecordHash,
        uint64 newIdentityVersion
    ) external;
    function updateMerchantIdentityRecord(
        bytes32 merchantIdHash,
        bytes32 previousIdentityRecordHash,
        bytes32 newIdentityRecordHash,
        uint64 newIdentityVersion
    ) external;
    function revokeMerchantAuthority(
        bytes32 merchantIdHash,
        bytes32 previousIdentityRecordHash,
        bytes32 newIdentityRecordHash,
        uint64 newIdentityVersion,
        bytes32 reasonCodeHash
    ) external;

    /// @notice Initial registration requires replacesPaymentIdHash == bytes32(0).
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

    function getReplacementLink(
        bytes32 previousPaymentIdHash
    ) external view returns (ReplacementLinkView memory);

    function getRecipientReservationOwner(
        bytes32 recipientCommitment
    ) external view returns (bytes32 paymentIdHash);

    function getTransferLocatorOwner(
        bytes32 transferLocatorHash
    ) external view returns (bytes32 paymentIdHash);

    function getMerchantAuthority(
        bytes32 merchantIdHash
    ) external view returns (address authority, uint32 authorityEpoch, bool active);

    function getMerchantIdentityRecord(
        bytes32 merchantIdHash
    ) external view returns (bytes32 identityRecordHash, uint64 identityVersion);
}
