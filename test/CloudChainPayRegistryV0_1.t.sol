// SPDX-License-Identifier: LicenseRef-CloudChainPay-Pending
pragma solidity ^0.8.24;

import "../contracts/CloudChainPayRegistryV0_1.sol";

interface Vm {
    function warp(uint256) external;
    function prank(address) external;
    function expectRevert() external;
    function assume(bool condition) external;
}

contract CloudChainPayRegistryV0_1Test {
    Vm private constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));

    bytes32 private constant OPTION_DOMAIN =
        keccak256("CLOUDCHAINPAY-REGISTRY-OPTION-V1");
    bytes32 private constant OPTIONS_DOMAIN =
        keccak256("CLOUDCHAINPAY-REGISTRY-OPTIONS-V1");

    CloudChainPayRegistryV0_1 private registry;
    bytes32 private merchantIdHash = keccak256("merchant-id");
    bytes32 private identityRecordHash = keccak256("identity-v1");
    address private merchantAuthority = address(0xA11CE);
    address private nextAuthority = address(0xB0B);

    function setUp() public {
        registry = new CloudChainPayRegistryV0_1();
        vm.prank(merchantAuthority);
        registry.registerMerchant(merchantIdHash, identityRecordHash);
    }

    function _input(
        bytes32 paymentIdHash,
        bytes32 recipientCommitment,
        uint64 expiresAt,
        bytes32 replacesPaymentIdHash
    ) private pure returns (ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input) {
        ICloudChainPayRegistryV0_1.PaymentOptionCommitment[] memory options =
            new ICloudChainPayRegistryV0_1.PaymentOptionCommitment[](1);
        bytes32 optionIdHash = keccak256(abi.encodePacked("option-1"));
        bytes32 chainRefHash = keccak256(abi.encodePacked("eip155:1"));
        bytes32 chainProfileHash = keccak256(abi.encodePacked("chain-profile-hash"));
        bytes32 assetRefHash = keccak256(abi.encodePacked("asset-ref-hash"));
        bytes32 bindingProfileHash = keccak256(abi.encodePacked("binding-profile"));
        bytes32 finalityProfileHash = keccak256(abi.encodePacked("finality-profile"));
        bytes32 optionHash = keccak256(
            abi.encode(
                OPTION_DOMAIN,
                optionIdHash,
                chainRefHash,
                chainProfileHash,
                assetRefHash,
                recipientCommitment,
                bindingProfileHash,
                finalityProfileHash
            )
        );
        options[0] = ICloudChainPayRegistryV0_1.PaymentOptionCommitment({
            optionIdHash: optionIdHash,
            chainRefHash: chainRefHash,
            chainProfileHash: chainProfileHash,
            assetRefHash: assetRefHash,
            recipientCommitment: recipientCommitment,
            bindingProfileHash: bindingProfileHash,
            finalityProfileHash: finalityProfileHash,
            optionCommitmentHash: optionHash
        });
        bytes32[] memory optionHashes = new bytes32[](1);
        optionHashes[0] = optionHash;
        bytes32 optionsHash = keccak256(abi.encode(OPTIONS_DOMAIN, optionHashes));

        input = ICloudChainPayRegistryV0_1.PaymentRegistrationInput({
            paymentIdHash: paymentIdHash,
            intentHash: keccak256(abi.encodePacked("intent", paymentIdHash)),
            merchantIdHash: keccak256("merchant-id"),
            orderReferenceHash: keccak256("order-reference"),
            replacesPaymentIdHash: replacesPaymentIdHash,
            optionsCommitment: optionsHash,
            expiresAt: expiresAt,
            options: options
        });
    }

    function _register(bytes32 paymentId, bytes32 recipient, uint64 expiresAt) private {
        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            _input(paymentId, recipient, expiresAt, bytes32(0));
        vm.prank(merchantAuthority);
        registry.registerPayment(input);
    }


    function testUnauthorizedAddressCannotMutateOrClaimMerchantPayment() public {
        bytes32 paymentId = keccak256("payment-unauthorized");
        _register(paymentId, keccak256("recipient-unauthorized"), uint64(block.timestamp + 1000));

        vm.expectRevert();
        vm.prank(address(0xDEAD));
        registry.cancelPayment(paymentId, keccak256("attacker-cancel"));

        vm.expectRevert();
        vm.prank(address(0xDEAD));
        registry.claimSettlement(
            paymentId,
            keccak256(abi.encodePacked("intent", paymentId)),
            keccak256(abi.encodePacked("option-1")),
            keccak256("attacker-locator")
        );

        ICloudChainPayRegistryV0_1.PaymentRegistrationView memory viewData =
            registry.getPaymentRegistration(paymentId);
        require(viewData.status == ICloudChainPayRegistryV0_1.PaymentStatus.REGISTERED,
            "unauthorized call mutated payment");
        require(registry.getSettlementClaim(paymentId).status ==
            ICloudChainPayRegistryV0_1.ClaimStatus.NONE, "unauthorized call created claim");
    }

    function testDuplicateOptionIdsAreRejected() public {
        bytes32 paymentId = keccak256("payment-duplicate-option");
        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            _input(paymentId, keccak256("recipient-duplicate-option"),
                uint64(block.timestamp + 1000), bytes32(0));
        ICloudChainPayRegistryV0_1.PaymentOptionCommitment memory option = input.options[0];
        input.options = new ICloudChainPayRegistryV0_1.PaymentOptionCommitment[](2);
        input.options[0] = option;
        input.options[1] = option;

        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.registerPayment(input);
        require(registry.getPaymentRegistration(paymentId).status ==
            ICloudChainPayRegistryV0_1.PaymentStatus.NONE,
            "duplicate option registration partially persisted");
    }

    function testOptionCountAboveProtocolLimitIsRejected() public {
        bytes32 paymentId = keccak256("payment-too-many-options");
        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            _input(paymentId, keccak256("recipient-too-many-options"),
                uint64(block.timestamp + 1000), bytes32(0));
        input.options = new ICloudChainPayRegistryV0_1.PaymentOptionCommitment[](17);

        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.registerPayment(input);
        require(registry.getPaymentRegistration(paymentId).status ==
            ICloudChainPayRegistryV0_1.PaymentStatus.NONE,
            "oversized option registration partially persisted");
    }

    function testMerchantIdBootstrapIsFirstComeFirstServed() public {
        bytes32 victimMerchantId = keccak256("victim-merchant-id");
        bytes32 attackerRecord = keccak256("attacker-asserted-identity");
        address attacker = address(0xBAD);

        vm.prank(attacker);
        registry.registerMerchant(victimMerchantId, attackerRecord);

        vm.expectRevert();
        vm.prank(address(0xCAFE));
        registry.registerMerchant(victimMerchantId, keccak256("legitimate-identity"));

        (address authority, uint32 epoch, bool active) =
            registry.getMerchantAuthority(victimMerchantId);
        require(authority == attacker && epoch == 1 && active,
            "bootstrap behavior changed; update the documented blocker");
    }


    function testOptionCommitmentMismatchIsRejectedAtomically() public {
        bytes32 paymentId = keccak256("payment-option-hash-mismatch");
        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            _input(paymentId, keccak256("recipient-option-hash-mismatch"),
                uint64(block.timestamp + 1000), bytes32(0));
        input.options[0].optionCommitmentHash = keccak256("incorrect-option-commitment");

        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.registerPayment(input);
        require(
            registry.getPaymentRegistration(paymentId).status ==
                ICloudChainPayRegistryV0_1.PaymentStatus.NONE,
            "option commitment mismatch partially persisted"
        );
    }

    function testOrderedOptionsCommitmentMismatchIsRejectedAtomically() public {
        bytes32 paymentId = keccak256("payment-options-hash-mismatch");
        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            _input(paymentId, keccak256("recipient-options-hash-mismatch"),
                uint64(block.timestamp + 1000), bytes32(0));
        input.optionsCommitment = keccak256("incorrect-options-commitment");

        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.registerPayment(input);
        require(
            registry.getPaymentRegistration(paymentId).status ==
                ICloudChainPayRegistryV0_1.PaymentStatus.NONE,
            "ordered options commitment mismatch partially persisted"
        );
    }

    function testCPREG1KnownVectorMatchesSolidityImplementation() public {
        ICloudChainPayRegistryV0_1.PaymentOptionCommitment[] memory options =
            new ICloudChainPayRegistryV0_1.PaymentOptionCommitment[](1);
        options[0] = ICloudChainPayRegistryV0_1.PaymentOptionCommitment({
            optionIdHash: 0xc7c63b8bafc33aa5221fea52672881776f7b9d1aa8eebc29f8c758178230dd1a,
            chainRefHash: 0x38b2caf37cccf00b6fbc0feb1e534daf567950e4d48066d0e3669028fe5f83e6,
            chainProfileHash: 0x5b3370a8dc5d71bb00cd0094c24baa0d7a597544367e29f06e7ff9f18f05c2e2,
            assetRefHash: 0x544e41150e051f63e6f68fd7829a2a986628be180e6ecbba2eab46ced71f755f,
            recipientCommitment: 0x5ddb215f00b957d48d5f15582af06580d5ba1cdfbab758295e8285ec5468730c,
            bindingProfileHash: 0x5b80037c5c146802f9daa67583fe7784c3b020f525ccf2c72664d66d56dd7316,
            finalityProfileHash: 0x095c733009cd1ea73dc95e3f57f83dc14df7e7d360602e511aaf8132a23a328c,
            optionCommitmentHash: 0x3f6015583efaeb9116124547daeb9c2f0ed1cfc64fb4aa5d517b04d3c9b0a7c0
        });
        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            ICloudChainPayRegistryV0_1.PaymentRegistrationInput({
                paymentIdHash: keccak256("cp-reg-vector-payment"),
                intentHash: keccak256("cp-reg-vector-intent"),
                merchantIdHash: merchantIdHash,
                orderReferenceHash: keccak256("cp-reg-vector-order"),
                replacesPaymentIdHash: bytes32(0),
                optionsCommitment: 0x9aedd321f223560072e2bce80b1ddbd3a45fd8b11697da4c30fd0f89b4dccc31,
                expiresAt: uint64(block.timestamp + 1000),
                options: options
            });

        vm.prank(merchantAuthority);
        registry.registerPayment(input);
        ICloudChainPayRegistryV0_1.PaymentRegistrationView memory viewData =
            registry.getPaymentRegistration(input.paymentIdHash);
        require(
            viewData.optionsCommitment == input.optionsCommitment,
            "CP-REG-1 Python/JavaScript vector differs from Solidity"
        );
    }

    function testNamespaceIsDeploymentAndChainScoped() public view {
        require(registry.registryNamespaceId() != bytes32(0), "namespace is zero");
        require(registry.registrySchemaVersion() == 1, "wrong schema version");
        bytes32 namespaceDomain = keccak256(bytes("CLOUDCHAINPAY-REGISTRY-NAMESPACE-V1"));
        bytes32 expectedNamespace = keccak256(abi.encode(
            namespaceDomain,
            block.chainid,
            address(registry),
            uint32(1),
            keccak256(bytes("0.1"))
        ));
        require(
            registry.registryNamespaceId() == expectedNamespace,
            "Registry Namespace derivation mismatch"
        );
        require(
            keccak256(bytes(registry.protocolVersion())) == keccak256(bytes("0.1")),
            "wrong protocol version"
        );
    }

    function testMerchantIdentityHistoryIsMonotonicAndTerminalOnRevocation() public {
        bytes32 record2 = keccak256("identity-v2");
        vm.prank(merchantAuthority);
        registry.updateMerchantIdentityRecord(merchantIdHash, identityRecordHash, record2, 2);

        bytes32 record3 = keccak256("identity-v3");
        vm.prank(merchantAuthority);
        registry.rotateMerchantAuthority(
            merchantIdHash, nextAuthority, record2, record3, 3
        );
        (address authority, uint32 epoch, bool active) =
            registry.getMerchantAuthority(merchantIdHash);
        require(authority == nextAuthority && epoch == 2 && active, "rotation mismatch");

        bytes32 record4 = keccak256("identity-v4-revoked");
        vm.prank(nextAuthority);
        registry.revokeMerchantAuthority(
            merchantIdHash, record3, record4, 4, keccak256("revocation")
        );
        (bytes32 latestHash, uint64 latestVersion) =
            registry.getMerchantIdentityRecord(merchantIdHash);
        (authority, epoch, active) = registry.getMerchantAuthority(merchantIdHash);
        require(latestHash == record4 && latestVersion == 4, "identity history mismatch");
        require(authority == nextAuthority && epoch == 2 && !active, "revocation mismatch");

        vm.expectRevert();
        vm.prank(nextAuthority);
        registry.updateMerchantIdentityRecord(
            merchantIdHash, record4, keccak256("identity-v5"), 5
        );
    }

    function testIdentityRecordUpdateRejectsWrongPredecessorAndVersion() public {
        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.updateMerchantIdentityRecord(
            merchantIdHash, keccak256("wrong"), keccak256("identity-v2"), 2
        );
        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.updateMerchantIdentityRecord(
            merchantIdHash, identityRecordHash, keccak256("identity-v2"), 3
        );
    }

    function testRegistrationReservesRecipientPermanently() public {
        bytes32 payment1 = keccak256("payment-1");
        bytes32 recipient = keccak256("recipient-1");
        _register(payment1, recipient, uint64(block.timestamp + 1000));
        vm.prank(merchantAuthority);
        registry.cancelPayment(payment1, keccak256("cancelled"));

        vm.expectRevert();
        _register(keccak256("payment-2"), recipient, uint64(block.timestamp + 1000));
        require(
            registry.getRecipientReservationOwner(recipient) == payment1,
            "recipient reservation was released"
        );
    }

    function testClaimReservesPaymentAndTransferLocatorPermanently() public {
        bytes32 payment1 = keccak256("payment-1");
        bytes32 recipient1 = keccak256("recipient-1");
        bytes32 locator = keccak256("transfer-locator-1");
        uint64 expiry = uint64(block.timestamp + 1000);
        _register(payment1, recipient1, expiry);
        bytes32 intentHash = keccak256(abi.encodePacked("intent", payment1));
        bytes32 optionIdHash = keccak256(abi.encodePacked("option-1"));

        vm.prank(merchantAuthority);
        registry.claimSettlement(payment1, intentHash, optionIdHash, locator);
        require(registry.getTransferLocatorOwner(locator) == payment1, "locator not reserved");

        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.claimSettlement(payment1, intentHash, optionIdHash, keccak256("another-locator"));

        vm.prank(merchantAuthority);
        registry.invalidateSettlementClaim(payment1, keccak256("claim-invalidated"));
        require(
            registry.getTransferLocatorOwner(locator) == payment1,
            "invalidated claim released locator"
        );

        bytes32 payment2 = keccak256("payment-2");
        _register(payment2, keccak256("recipient-2"), expiry);
        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.claimSettlement(
            payment2,
            keccak256(abi.encodePacked("intent", payment2)),
            optionIdHash,
            locator
        );
    }

    function testExpiryCutoffIsExclusive() public {
        bytes32 payment = keccak256("payment-expiry");
        uint64 expiry = uint64(block.timestamp + 100);
        _register(payment, keccak256("recipient-expiry"), expiry);
        vm.warp(expiry);
        ICloudChainPayRegistryV0_1.PaymentRegistrationView memory viewData =
            registry.getPaymentRegistration(payment);
        require(viewData.status == ICloudChainPayRegistryV0_1.PaymentStatus.EXPIRED, "effective expiry missing");
        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.claimSettlement(
            payment,
            keccak256(abi.encodePacked("intent", payment)),
            keccak256(abi.encodePacked("option-1")),
            keccak256("late-locator")
        );
        registry.expirePayment(payment);
        viewData = registry.getPaymentRegistration(payment);
        require(viewData.status == ICloudChainPayRegistryV0_1.PaymentStatus.EXPIRED, "expiry transition failed");
    }

    function testReplacementIsAtomicAndRecordsLink() public {
        bytes32 previous = keccak256("payment-previous");
        bytes32 replacement = keccak256("payment-replacement");
        bytes32 oldRecipient = keccak256("recipient-old");
        bytes32 newRecipient = keccak256("recipient-new");
        uint64 expiry = uint64(block.timestamp + 1000);
        _register(previous, oldRecipient, expiry);

        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            _input(replacement, newRecipient, expiry, previous);
        vm.prank(merchantAuthority);
        registry.replacePayment(previous, input, keccak256("replacement-reason"));

        ICloudChainPayRegistryV0_1.PaymentRegistrationView memory oldView =
            registry.getPaymentRegistration(previous);
        ICloudChainPayRegistryV0_1.PaymentRegistrationView memory newView =
            registry.getPaymentRegistration(replacement);
        require(oldView.status == ICloudChainPayRegistryV0_1.PaymentStatus.SUPERSEDED, "old not superseded");
        require(newView.status == ICloudChainPayRegistryV0_1.PaymentStatus.REGISTERED, "new not registered");
        ICloudChainPayRegistryV0_1.ReplacementLinkView memory link =
            registry.getReplacementLink(previous);
        require(link.replacementPaymentIdHash == replacement, "replacement link missing");
        require(
            registry.getRecipientReservationOwner(oldRecipient) == previous,
            "old recipient reservation released"
        );
    }

    function testExpiredPaymentReplacementPreservesExpiredState() public {
        bytes32 previous = keccak256("payment-expired-previous");
        bytes32 replacement = keccak256("payment-expired-replacement");
        uint64 expiry = uint64(block.timestamp + 100);
        _register(previous, keccak256("recipient-expired-old"), expiry);
        vm.warp(expiry);

        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            _input(replacement, keccak256("recipient-expired-new"), uint64(block.timestamp + 1000), previous);
        vm.prank(merchantAuthority);
        registry.replacePayment(previous, input, keccak256("late-replacement"));

        ICloudChainPayRegistryV0_1.PaymentRegistrationView memory oldView =
            registry.getPaymentRegistration(previous);
        require(oldView.status == ICloudChainPayRegistryV0_1.PaymentStatus.EXPIRED, "expired state rewritten");
        ICloudChainPayRegistryV0_1.ReplacementLinkView memory link =
            registry.getReplacementLink(previous);
        require(
            link.previousRegistrationState == ICloudChainPayRegistryV0_1.PaymentStatus.EXPIRED,
            "expired replacement link state mismatch"
        );
    }

    function testReplacementFailureLeavesOldPaymentRegistered() public {
        bytes32 previous = keccak256("payment-atomic-old");
        bytes32 replacement = keccak256("payment-atomic-new");
        bytes32 recipient = keccak256("recipient-atomic");
        uint64 expiry = uint64(block.timestamp + 1000);
        _register(previous, recipient, expiry);

        ICloudChainPayRegistryV0_1.PaymentRegistrationInput memory input =
            _input(replacement, recipient, expiry, previous);
        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.replacePayment(previous, input, keccak256("replacement-reason"));

        ICloudChainPayRegistryV0_1.PaymentRegistrationView memory oldView =
            registry.getPaymentRegistration(previous);
        require(oldView.status == ICloudChainPayRegistryV0_1.PaymentStatus.REGISTERED, "failed replacement mutated old state");
        require(
            registry.getPaymentRegistration(replacement).status ==
                ICloudChainPayRegistryV0_1.PaymentStatus.NONE,
            "failed replacement registered new payment"
        );
    }

    function testFuzzRecipientReservationCannotBeReused(bytes32 recipient) public {
        vm.assume(recipient != bytes32(0));
        bytes32 payment1 = keccak256(abi.encodePacked("recipient-owner", recipient));
        bytes32 payment2 = keccak256(abi.encodePacked("recipient-attacker", recipient));
        uint64 expiry = uint64(block.timestamp + 1000);
        _register(payment1, recipient, expiry);
        vm.prank(merchantAuthority);
        registry.cancelPayment(payment1, keccak256("cancelled"));
        vm.expectRevert();
        _register(payment2, recipient, expiry);
        require(registry.getRecipientReservationOwner(recipient) == payment1, "recipient owner changed");
    }

    function testFuzzTransferLocatorReservationCannotBeReused(bytes32 locator) public {
        vm.assume(locator != bytes32(0));
        bytes32 payment1 = keccak256(abi.encodePacked("locator-owner", locator));
        bytes32 payment2 = keccak256(abi.encodePacked("locator-attacker", locator));
        uint64 expiry = uint64(block.timestamp + 1000);
        _register(payment1, keccak256(abi.encodePacked("recipient-a", locator)), expiry);
        _register(payment2, keccak256(abi.encodePacked("recipient-b", locator)), expiry);
        bytes32 optionIdHash = keccak256(abi.encodePacked("option-1"));
        vm.prank(merchantAuthority);
        registry.claimSettlement(
            payment1,
            keccak256(abi.encodePacked("intent", payment1)),
            optionIdHash,
            locator
        );
        vm.expectRevert();
        vm.prank(merchantAuthority);
        registry.claimSettlement(
            payment2,
            keccak256(abi.encodePacked("intent", payment2)),
            optionIdHash,
            locator
        );
        require(registry.getTransferLocatorOwner(locator) == payment1, "locator owner changed");
    }

    function testFuzzPaymentIdCannotBeRegisteredTwice(bytes32 paymentId) public {
        vm.assume(paymentId != bytes32(0));
        uint64 expiry = uint64(block.timestamp + 1000);
        _register(paymentId, keccak256(abi.encodePacked("first-recipient", paymentId)), expiry);
        vm.expectRevert();
        _register(paymentId, keccak256(abi.encodePacked("second-recipient", paymentId)), expiry);
        require(
            registry.getPaymentRegistration(paymentId).status ==
                ICloudChainPayRegistryV0_1.PaymentStatus.REGISTERED,
            "original payment registration changed"
        );
    }

    function testDifferentRegistryDeploymentsHaveDifferentNamespaces() public {
        CloudChainPayRegistryV0_1 another = new CloudChainPayRegistryV0_1();
        require(
            registry.registryNamespaceId() != another.registryNamespaceId(),
            "Registry Namespace must include deployment address"
        );
    }
}
