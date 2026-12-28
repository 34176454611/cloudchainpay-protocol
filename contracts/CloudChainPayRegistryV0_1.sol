// SPDX-License-Identifier: LicenseRef-CloudChainPay-Pending
// Draft implementation. Replace the LicenseRef after the repository license is selected.
pragma solidity ^0.8.24;

import "./ICloudChainPayRegistryV0_1.sol";

/// @notice Non-upgradeable Registry draft. It records merchant declarations only.
/// @dev Does not verify external-chain transfers, signatures, token semantics, or finality.
contract CloudChainPayRegistryV0_1 is ICloudChainPayRegistryV0_1 {
    bytes32 private constant NAMESPACE_DOMAIN =
        keccak256("CLOUDCHAINPAY-REGISTRY-NAMESPACE-V1");
    bytes32 private constant OPTION_DOMAIN =
        keccak256("CLOUDCHAINPAY-REGISTRY-OPTION-V1");
    bytes32 private constant OPTIONS_DOMAIN =
        keccak256("CLOUDCHAINPAY-REGISTRY-OPTIONS-V1");
    uint32 private constant SCHEMA_VERSION = 1;
    uint256 private constant MAX_OPTIONS = 16;

    struct MerchantAuthorityData {
        address authority;
        uint32 epoch;
        bool active;
        bytes32 identityRecordHash;
        uint64 identityVersion;
    }

    struct PaymentData {
        bytes32 intentHash;
        bytes32 merchantIdHash;
        bytes32 orderReferenceHash;
        bytes32 replacesPaymentIdHash;
        bytes32 optionsCommitment;
        uint64 registeredAt;
        uint64 expiresAt;
        uint32 authorityEpoch;
        PaymentStatus status;
        bytes32[] optionIdHashes;
    }

    bytes32 private immutable _namespaceId;
    mapping(bytes32 => MerchantAuthorityData) private _merchantAuthorities;
    mapping(bytes32 => PaymentData) private _payments;
    mapping(bytes32 => SettlementClaimView) private _claims;
    mapping(bytes32 => ReplacementLinkView) private _replacementLinks;
    mapping(bytes32 => bytes32) private _recipientOwners;
    mapping(bytes32 => bytes32) private _transferLocatorOwners;

    constructor() {
        _namespaceId = keccak256(
            abi.encode(
                NAMESPACE_DOMAIN,
                block.chainid,
                address(this),
                SCHEMA_VERSION,
                keccak256(bytes("0.1"))
            )
        );
    }

    function protocolVersion() external pure override returns (string memory) {
        return "0.1";
    }

    function registrySchemaVersion() external pure override returns (uint32) {
        return SCHEMA_VERSION;
    }

    function registryNamespaceId() external view override returns (bytes32) {
        return _namespaceId;
    }

    function registerMerchant(bytes32 merchantIdHash, bytes32 identityRecordHash)
        external override
    {
        require(merchantIdHash != bytes32(0), "ZERO_MERCHANT");
        require(identityRecordHash != bytes32(0), "ZERO_IDENTITY_RECORD");
        MerchantAuthorityData storage merchant = _merchantAuthorities[merchantIdHash];
        require(merchant.epoch == 0, "MERCHANT_ALREADY_REGISTERED");
        merchant.authority = msg.sender;
        merchant.epoch = 1;
        merchant.active = true;
        merchant.identityRecordHash = identityRecordHash;
        merchant.identityVersion = 1;
        emit MerchantAuthorityRegistered(merchantIdHash, msg.sender, 1, 1, identityRecordHash);
    }

    function rotateMerchantAuthority(
        bytes32 merchantIdHash,
        address newAuthority,
        bytes32 previousIdentityRecordHash,
        bytes32 newIdentityRecordHash,
        uint64 newIdentityVersion
    ) external override {
        MerchantAuthorityData storage merchant = _merchantAuthorities[merchantIdHash];
        _requireMerchantAuthority(merchant);
        require(newAuthority != address(0), "ZERO_NEW_AUTHORITY");
        require(newAuthority != merchant.authority, "SAME_AUTHORITY");
        _advanceIdentityRecord(
            merchant, previousIdentityRecordHash, newIdentityRecordHash, newIdentityVersion
        );
        require(merchant.epoch < type(uint32).max, "AUTHORITY_EPOCH_OVERFLOW");
        address previous = merchant.authority;
        merchant.authority = newAuthority;
        merchant.epoch += 1;
        emit MerchantAuthorityRotated(
            merchantIdHash,
            previous,
            newAuthority,
            merchant.epoch,
            merchant.identityVersion,
            merchant.identityRecordHash
        );
    }

    function updateMerchantIdentityRecord(
        bytes32 merchantIdHash,
        bytes32 previousIdentityRecordHash,
        bytes32 newIdentityRecordHash,
        uint64 newIdentityVersion
    ) external override {
        MerchantAuthorityData storage merchant = _merchantAuthorities[merchantIdHash];
        _requireMerchantAuthority(merchant);
        bytes32 previous = merchant.identityRecordHash;
        _advanceIdentityRecord(
            merchant, previousIdentityRecordHash, newIdentityRecordHash, newIdentityVersion
        );
        emit MerchantIdentityRecordUpdated(
            merchantIdHash,
            previous,
            newIdentityRecordHash,
            newIdentityVersion,
            merchant.epoch
        );
    }

    function revokeMerchantAuthority(
        bytes32 merchantIdHash,
        bytes32 previousIdentityRecordHash,
        bytes32 newIdentityRecordHash,
        uint64 newIdentityVersion,
        bytes32 reasonCodeHash
    ) external override {
        MerchantAuthorityData storage merchant = _merchantAuthorities[merchantIdHash];
        _requireMerchantAuthority(merchant);
        require(reasonCodeHash != bytes32(0), "ZERO_REASON");
        _advanceIdentityRecord(
            merchant, previousIdentityRecordHash, newIdentityRecordHash, newIdentityVersion
        );
        address previous = merchant.authority;
        merchant.active = false;
        emit MerchantAuthorityRevoked(
            merchantIdHash,
            previous,
            merchant.epoch,
            merchant.identityVersion,
            merchant.identityRecordHash,
            reasonCodeHash
        );
    }

    function registerPayment(PaymentRegistrationInput calldata input) external override {
        require(input.replacesPaymentIdHash == bytes32(0), "USE_REPLACE_PAYMENT");
        _registerPayment(input);
    }

    function expirePayment(bytes32 paymentIdHash) external override {
        PaymentData storage payment = _payments[paymentIdHash];
        require(payment.status == PaymentStatus.REGISTERED, "NOT_REGISTERED");
        require(block.timestamp >= payment.expiresAt, "NOT_EXPIRED");
        payment.status = PaymentStatus.EXPIRED;
        emit PaymentExpired(paymentIdHash);
    }

    function cancelPayment(bytes32 paymentIdHash, bytes32 reasonCodeHash) external override {
        PaymentData storage payment = _payments[paymentIdHash];
        _requirePaymentAuthority(payment);
        require(reasonCodeHash != bytes32(0), "ZERO_REASON");
        require(payment.status == PaymentStatus.REGISTERED, "INVALID_PAYMENT_STATE");
        require(block.timestamp < payment.expiresAt, "PAYMENT_EXPIRED");
        payment.status = PaymentStatus.CANCELLED;
        emit PaymentCancelled(paymentIdHash, reasonCodeHash);
    }

    function invalidatePaymentRegistration(
        bytes32 paymentIdHash,
        bytes32 reasonCodeHash
    ) external override {
        PaymentData storage payment = _payments[paymentIdHash];
        _requirePaymentAuthority(payment);
        require(reasonCodeHash != bytes32(0), "ZERO_REASON");
        require(
            payment.status == PaymentStatus.REGISTERED ||
            payment.status == PaymentStatus.SETTLED,
            "INVALID_PAYMENT_STATE"
        );
        if (payment.status == PaymentStatus.REGISTERED) {
            require(block.timestamp < payment.expiresAt, "PAYMENT_EXPIRED");
        }
        SettlementClaimView storage claim = _claims[paymentIdHash];
        if (claim.status == ClaimStatus.CLAIMED) {
            claim.status = ClaimStatus.INVALIDATED;
            claim.reasonCodeHash = reasonCodeHash;
            emit SettlementClaimInvalidated(
                paymentIdHash, claim.transferLocatorHash, reasonCodeHash
            );
        }
        payment.status = PaymentStatus.INVALIDATED;
        emit PaymentInvalidated(paymentIdHash, reasonCodeHash);
    }

    function replacePayment(
        bytes32 previousPaymentIdHash,
        PaymentRegistrationInput calldata replacementInput,
        bytes32 replacementReasonCodeHash
    ) external override {
        PaymentData storage previous = _payments[previousPaymentIdHash];
        _requirePaymentAuthority(previous);
        require(replacementReasonCodeHash != bytes32(0), "ZERO_REASON");
        require(previousPaymentIdHash != replacementInput.paymentIdHash, "SAME_PAYMENT_ID");
        require(
            replacementInput.replacesPaymentIdHash == previousPaymentIdHash,
            "REPLACEMENT_LINK_MISMATCH"
        );
        require(
            replacementInput.merchantIdHash == previous.merchantIdHash,
            "MERCHANT_MISMATCH"
        );
        require(
            replacementInput.orderReferenceHash == previous.orderReferenceHash,
            "ORDER_REFERENCE_MISMATCH"
        );
        require(_replacementLinks[previousPaymentIdHash].replacementPaymentIdHash == bytes32(0),
            "ALREADY_REPLACED");
        require(_claims[previousPaymentIdHash].status == ClaimStatus.NONE, "OLD_PAYMENT_CLAIMED");

        // Initialize the replacement-state sentinel explicitly; all valid branches below overwrite it.
        PaymentStatus previousState = PaymentStatus.NONE;
        if (previous.status == PaymentStatus.REGISTERED) {
            if (block.timestamp < previous.expiresAt) {
                previousState = PaymentStatus.REGISTERED;
            } else {
                previousState = PaymentStatus.EXPIRED;
                previous.status = PaymentStatus.EXPIRED;
                emit PaymentExpired(previousPaymentIdHash);
            }
        } else if (previous.status == PaymentStatus.EXPIRED) {
            previousState = PaymentStatus.EXPIRED;
        } else {
            revert("INVALID_PREVIOUS_STATE");
        }

        _registerPayment(replacementInput);
        if (previousState == PaymentStatus.REGISTERED) {
            previous.status = PaymentStatus.SUPERSEDED;
            emit PaymentSuperseded(previousPaymentIdHash, replacementInput.paymentIdHash);
        }

        ReplacementLinkView storage link = _replacementLinks[previousPaymentIdHash];
        link.previousPaymentIdHash = previousPaymentIdHash;
        link.replacementPaymentIdHash = replacementInput.paymentIdHash;
        link.merchantIdHash = previous.merchantIdHash;
        link.orderReferenceHash = previous.orderReferenceHash;
        link.replacementReasonCodeHash = replacementReasonCodeHash;
        link.previousRegistrationState = previousState;
        link.linkBlockNumber = uint64(block.number);
        link.linkBlockTimestamp = uint64(block.timestamp);

        emit PaymentIntentReplacementLinked(
            previousPaymentIdHash,
            replacementInput.paymentIdHash,
            previous.merchantIdHash,
            previous.orderReferenceHash,
            replacementReasonCodeHash,
            previousState,
            uint64(block.number)
        );
    }

    function claimSettlement(
        bytes32 paymentIdHash,
        bytes32 intentHash,
        bytes32 optionIdHash,
        bytes32 transferLocatorHash
    ) external override {
        PaymentData storage payment = _payments[paymentIdHash];
        _requirePaymentAuthority(payment);
        require(payment.status == PaymentStatus.REGISTERED, "NOT_REGISTERED");
        require(block.timestamp < payment.expiresAt, "PAYMENT_EXPIRED");
        require(intentHash == payment.intentHash, "INTENT_HASH_MISMATCH");
        require(_containsOption(payment, optionIdHash), "UNKNOWN_OPTION");
        require(transferLocatorHash != bytes32(0), "ZERO_TRANSFER_LOCATOR");
        require(_claims[paymentIdHash].status == ClaimStatus.NONE, "PAYMENT_ALREADY_CLAIMED");
        require(_transferLocatorOwners[transferLocatorHash] == bytes32(0), "LOCATOR_ALREADY_CLAIMED");

        MerchantAuthorityData storage merchant = _merchantAuthorities[payment.merchantIdHash];
        _claims[paymentIdHash] = SettlementClaimView({
            intentHash: intentHash,
            optionIdHash: optionIdHash,
            transferLocatorHash: transferLocatorHash,
            claimant: msg.sender,
            authorityEpoch: merchant.epoch,
            status: ClaimStatus.CLAIMED,
            reasonCodeHash: bytes32(0)
        });
        _transferLocatorOwners[transferLocatorHash] = paymentIdHash;
        payment.status = PaymentStatus.SETTLED;
        emit SettlementClaimed(
            paymentIdHash, transferLocatorHash, optionIdHash, msg.sender, merchant.epoch
        );
    }

    function invalidateSettlementClaim(bytes32 paymentIdHash, bytes32 reasonCodeHash)
        external override
    {
        PaymentData storage payment = _payments[paymentIdHash];
        _requirePaymentAuthority(payment);
        require(reasonCodeHash != bytes32(0), "ZERO_REASON");
        SettlementClaimView storage claim = _claims[paymentIdHash];
        require(payment.status == PaymentStatus.SETTLED, "NOT_SETTLED");
        require(claim.status == ClaimStatus.CLAIMED, "NO_ACTIVE_CLAIM");
        claim.status = ClaimStatus.INVALIDATED;
        claim.reasonCodeHash = reasonCodeHash;
        payment.status = PaymentStatus.INVALIDATED;
        emit SettlementClaimInvalidated(
            paymentIdHash, claim.transferLocatorHash, reasonCodeHash
        );
        emit PaymentInvalidated(paymentIdHash, reasonCodeHash);
    }

    function getPaymentRegistration(bytes32 paymentIdHash)
        external
        view override
        returns (PaymentRegistrationView memory result)
    {
        PaymentData storage payment = _payments[paymentIdHash];
        PaymentStatus effectiveStatus = payment.status;
        if (
            effectiveStatus == PaymentStatus.REGISTERED &&
            block.timestamp >= payment.expiresAt
        ) {
            effectiveStatus = PaymentStatus.EXPIRED;
        }
        result = PaymentRegistrationView({
            intentHash: payment.intentHash,
            merchantIdHash: payment.merchantIdHash,
            orderReferenceHash: payment.orderReferenceHash,
            replacesPaymentIdHash: payment.replacesPaymentIdHash,
            optionsCommitment: payment.optionsCommitment,
            registeredAt: payment.registeredAt,
            expiresAt: payment.expiresAt,
            authorityEpoch: payment.authorityEpoch,
            status: effectiveStatus,
            optionCount: uint32(payment.optionIdHashes.length)
        });
    }

    function getSettlementClaim(bytes32 paymentIdHash)
        external
        view override
        returns (SettlementClaimView memory)
    {
        return _claims[paymentIdHash];
    }

    function getReplacementLink(bytes32 previousPaymentIdHash)
        external
        view override
        returns (ReplacementLinkView memory)
    {
        return _replacementLinks[previousPaymentIdHash];
    }

    function getRecipientReservationOwner(bytes32 recipientCommitment)
        external
        view override
        returns (bytes32)
    {
        return _recipientOwners[recipientCommitment];
    }

    function getTransferLocatorOwner(bytes32 transferLocatorHash)
        external
        view override
        returns (bytes32)
    {
        return _transferLocatorOwners[transferLocatorHash];
    }

    function getMerchantAuthority(bytes32 merchantIdHash)
        external
        view override
        returns (address authority, uint32 authorityEpoch, bool active)
    {
        MerchantAuthorityData storage merchant = _merchantAuthorities[merchantIdHash];
        return (merchant.authority, merchant.epoch, merchant.active);
    }

    function getMerchantIdentityRecord(bytes32 merchantIdHash)
        external
        view
        override
        returns (bytes32 identityRecordHash, uint64 identityVersion)
    {
        MerchantAuthorityData storage merchant = _merchantAuthorities[merchantIdHash];
        return (merchant.identityRecordHash, merchant.identityVersion);
    }

    function _registerPayment(PaymentRegistrationInput calldata input) internal {
        require(input.paymentIdHash != bytes32(0), "ZERO_PAYMENT_ID");
        // Exact equality against the NONE enum sentinel is the registration uniqueness guard.
        require(_payments[input.paymentIdHash].status == PaymentStatus.NONE, "PAYMENT_EXISTS");
        require(input.intentHash != bytes32(0), "ZERO_INTENT_HASH");
        require(input.merchantIdHash != bytes32(0), "ZERO_MERCHANT");
        require(input.orderReferenceHash != bytes32(0), "ZERO_ORDER_REFERENCE");
        require(input.optionsCommitment != bytes32(0), "ZERO_OPTIONS_COMMITMENT");
        require(input.expiresAt > block.timestamp, "INVALID_EXPIRATION");
        require(input.options.length > 0 && input.options.length <= MAX_OPTIONS, "INVALID_OPTION_COUNT");

        MerchantAuthorityData storage merchant = _merchantAuthorities[input.merchantIdHash];
        _requireMerchantAuthority(merchant);

        bytes32[] memory optionHashes = new bytes32[](input.options.length);
        for (uint256 i = 0; i < input.options.length; i++) {
            PaymentOptionCommitment calldata option = input.options[i];
            require(option.optionIdHash != bytes32(0), "ZERO_OPTION_ID");
            require(option.chainRefHash != bytes32(0), "ZERO_CHAIN_REF");
            require(option.chainProfileHash != bytes32(0), "ZERO_CHAIN_PROFILE");
            require(option.assetRefHash != bytes32(0), "ZERO_ASSET_REF");
            require(option.recipientCommitment != bytes32(0), "ZERO_RECIPIENT");
            require(option.bindingProfileHash != bytes32(0), "ZERO_BINDING_PROFILE");
            require(option.finalityProfileHash != bytes32(0), "ZERO_FINALITY_PROFILE");
            bytes32 computedOptionHash = keccak256(
                abi.encode(
                    OPTION_DOMAIN,
                    option.optionIdHash,
                    option.chainRefHash,
                    option.chainProfileHash,
                    option.assetRefHash,
                    option.recipientCommitment,
                    option.bindingProfileHash,
                    option.finalityProfileHash
                )
            );
            require(option.optionCommitmentHash == computedOptionHash, "OPTION_HASH_MISMATCH");
            for (uint256 j = 0; j < i; j++) {
                require(input.options[j].optionIdHash != option.optionIdHash, "DUPLICATE_OPTION");
            }
            bytes32 owner = _recipientOwners[option.recipientCommitment];
            require(owner == bytes32(0) || owner == input.paymentIdHash, "RECIPIENT_RESERVED");
            optionHashes[i] = computedOptionHash;
        }
        bytes32 computedOptionsCommitment = keccak256(
            abi.encode(OPTIONS_DOMAIN, optionHashes)
        );
        require(computedOptionsCommitment == input.optionsCommitment, "OPTIONS_HASH_MISMATCH");

        PaymentData storage payment = _payments[input.paymentIdHash];
        payment.intentHash = input.intentHash;
        payment.merchantIdHash = input.merchantIdHash;
        payment.orderReferenceHash = input.orderReferenceHash;
        payment.replacesPaymentIdHash = input.replacesPaymentIdHash;
        payment.optionsCommitment = input.optionsCommitment;
        payment.registeredAt = uint64(block.timestamp);
        payment.expiresAt = input.expiresAt;
        payment.authorityEpoch = merchant.epoch;
        payment.status = PaymentStatus.REGISTERED;
        for (uint256 i = 0; i < input.options.length; i++) {
            PaymentOptionCommitment calldata option = input.options[i];
            payment.optionIdHashes.push(option.optionIdHash);
            if (_recipientOwners[option.recipientCommitment] == bytes32(0)) {
                _recipientOwners[option.recipientCommitment] = input.paymentIdHash;
                emit PaymentRecipientReserved(option.recipientCommitment, input.paymentIdHash);
            }
        }
        emit PaymentRegistered(
            input.paymentIdHash,
            input.merchantIdHash,
            input.intentHash,
            input.optionsCommitment,
            input.expiresAt,
            merchant.epoch
        );
    }

    function _advanceIdentityRecord(
        MerchantAuthorityData storage merchant,
        bytes32 previousIdentityRecordHash,
        bytes32 newIdentityRecordHash,
        uint64 newIdentityVersion
    ) private {
        require(previousIdentityRecordHash == merchant.identityRecordHash, "IDENTITY_PREDECESSOR_MISMATCH");
        require(newIdentityRecordHash != bytes32(0), "ZERO_IDENTITY_RECORD");
        require(newIdentityRecordHash != previousIdentityRecordHash, "IDENTITY_RECORD_UNCHANGED");
        require(merchant.identityVersion < type(uint64).max, "IDENTITY_VERSION_OVERFLOW");
        require(newIdentityVersion == merchant.identityVersion + 1, "IDENTITY_VERSION_MISMATCH");
        merchant.identityRecordHash = newIdentityRecordHash;
        merchant.identityVersion = newIdentityVersion;
    }

    function _requireMerchantAuthority(MerchantAuthorityData storage merchant) private view {
        require(merchant.active && merchant.authority == msg.sender, "NOT_MERCHANT_AUTHORITY");
    }

    function _requirePaymentAuthority(PaymentData storage payment) private view {
        require(payment.status != PaymentStatus.NONE, "UNKNOWN_PAYMENT");
        MerchantAuthorityData storage merchant = _merchantAuthorities[payment.merchantIdHash];
        _requireMerchantAuthority(merchant);
    }

    function _containsOption(PaymentData storage payment, bytes32 optionIdHash)
        private
        view
        returns (bool)
    {
        for (uint256 i = 0; i < payment.optionIdHashes.length; i++) {
            if (payment.optionIdHashes[i] == optionIdHash) return true;
        }
        return false;
    }
}
