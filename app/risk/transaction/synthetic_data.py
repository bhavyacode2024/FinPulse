"""Clearly labelled synthetic transaction network dataset generator for AML decision support.

DISCLAIMER: This dataset contains synthetic entities and simulated topologies.
It is intended purely for algorithmic testing and academic demonstration.
It does NOT represent real financial institutions or individuals.
"""

from datetime import datetime, timezone

from app.schemas.transaction_network import (
    AccountNode,
    SharedIdentifierLink,
    TransactionEdge,
    TransactionGraphData,
)


def generate_synthetic_transaction_dataset() -> TransactionGraphData:
    """Generate a clearly labelled benchmark transaction network containing:

    1. Benign commercial & retail accounts (benign_1, benign_2, benign_3, merchant_hub).
    2. A 3-node circular transaction layering ring (ring_a -> ring_b -> ring_c -> ring_a).
    3. A 1-to-5 structuring / smurfing fan-out pattern (structurer_origin -> mule_1..5).
    4. A shared-device syndicate (syndicate_x, syndicate_y sharing device_id 'dev_compromised_99').
    """
    base_time = datetime(2026, 10, 1, 10, 0, 0, tzinfo=timezone.utc)

    nodes = [
        # --- Benign Background Accounts ---
        AccountNode(
            account_id="benign_1",
            account_type="individual",
            risk_tier="low",
            device_id="dev_clean_101",
            ip_address="192.168.1.10",
            declared_monthly_volume=5000.0,
        ),
        AccountNode(
            account_id="benign_2",
            account_type="individual",
            risk_tier="low",
            device_id="dev_clean_102",
            ip_address="192.168.1.11",
            declared_monthly_volume=6000.0,
        ),
        AccountNode(
            account_id="merchant_hub",
            account_type="corporate",
            risk_tier="standard",
            device_id="dev_merchant_corp",
            ip_address="10.0.0.1",
            declared_monthly_volume=250000.0,
        ),
        AccountNode(
            account_id="benign_3",
            account_type="individual",
            risk_tier="low",
            device_id="dev_clean_103",
            ip_address="192.168.1.12",
            declared_monthly_volume=4500.0,
        ),
        # --- Circular Flow Ring (A -> B -> C -> A) ---
        AccountNode(
            account_id="ring_node_a",
            account_type="corporate",
            risk_tier="high",
            device_id="dev_vpn_201",
            ip_address="45.33.32.1",
            declared_monthly_volume=100000.0,
        ),
        AccountNode(
            account_id="ring_node_b",
            account_type="corporate",
            risk_tier="high",
            device_id="dev_vpn_202",
            ip_address="45.33.32.2",
            declared_monthly_volume=100000.0,
        ),
        AccountNode(
            account_id="ring_node_c",
            account_type="corporate",
            risk_tier="high",
            device_id="dev_vpn_203",
            ip_address="45.33.32.3",
            declared_monthly_volume=100000.0,
        ),
        # --- Structuring / Fan-Out Source & Mules ---
        AccountNode(
            account_id="structurer_source",
            account_type="individual",
            risk_tier="high",
            device_id="dev_burner_300",
            ip_address="185.220.101.5",
            declared_monthly_volume=15000.0,
        ),
        AccountNode(account_id="mule_1", account_type="individual", risk_tier="standard"),
        AccountNode(account_id="mule_2", account_type="individual", risk_tier="standard"),
        AccountNode(account_id="mule_3", account_type="individual", risk_tier="standard"),
        AccountNode(account_id="mule_4", account_type="individual", risk_tier="standard"),
        AccountNode(account_id="mule_5", account_type="individual", risk_tier="standard"),
        # --- Shared Identifier Syndicate ---
        AccountNode(
            account_id="syndicate_acc_x",
            account_type="individual",
            risk_tier="standard",
            device_id="dev_compromised_99",
            phone_number="+1-555-0199",
        ),
        AccountNode(
            account_id="syndicate_acc_y",
            account_type="individual",
            risk_tier="standard",
            device_id="dev_compromised_99",
            phone_number="+1-555-0199",
        ),
    ]

    transactions = [
        # Benign retail transactions
        TransactionEdge(
            transaction_id="tx_b01",
            source_account_id="benign_1",
            target_account_id="merchant_hub",
            amount=150.0,
            timestamp=base_time,
            channel="ach",
        ),
        TransactionEdge(
            transaction_id="tx_b02",
            source_account_id="benign_2",
            target_account_id="merchant_hub",
            amount=280.0,
            timestamp=base_time,
            channel="ach",
        ),
        TransactionEdge(
            transaction_id="tx_b03",
            source_account_id="benign_3",
            target_account_id="benign_1",
            amount=75.0,
            timestamp=base_time,
            channel="internal",
        ),
        # Circular layering loop ($45,000 round-trip)
        TransactionEdge(
            transaction_id="tx_ring_1",
            source_account_id="ring_node_a",
            target_account_id="ring_node_b",
            amount=45000.0,
            timestamp=base_time,
            channel="wire",
        ),
        TransactionEdge(
            transaction_id="tx_ring_2",
            source_account_id="ring_node_b",
            target_account_id="ring_node_c",
            amount=44500.0,
            timestamp=base_time,
            channel="wire",
        ),
        TransactionEdge(
            transaction_id="tx_ring_3",
            source_account_id="ring_node_c",
            target_account_id="ring_node_a",
            amount=44000.0,
            timestamp=base_time,
            channel="wire",
        ),
        # Structuring fan-out (just below $10,000 BSA reporting threshold)
        TransactionEdge(
            transaction_id="tx_smurf_1",
            source_account_id="structurer_source",
            target_account_id="mule_1",
            amount=9800.0,
            timestamp=base_time,
            channel="wire",
        ),
        TransactionEdge(
            transaction_id="tx_smurf_2",
            source_account_id="structurer_source",
            target_account_id="mule_2",
            amount=9750.0,
            timestamp=base_time,
            channel="wire",
        ),
        TransactionEdge(
            transaction_id="tx_smurf_3",
            source_account_id="structurer_source",
            target_account_id="mule_3",
            amount=9900.0,
            timestamp=base_time,
            channel="wire",
        ),
        TransactionEdge(
            transaction_id="tx_smurf_4",
            source_account_id="structurer_source",
            target_account_id="mule_4",
            amount=9850.0,
            timestamp=base_time,
            channel="wire",
        ),
        TransactionEdge(
            transaction_id="tx_smurf_5",
            source_account_id="structurer_source",
            target_account_id="mule_5",
            amount=9950.0,
            timestamp=base_time,
            channel="wire",
        ),
        # Inter-syndicate transfer
        TransactionEdge(
            transaction_id="tx_synd_1",
            source_account_id="syndicate_acc_x",
            target_account_id="syndicate_acc_y",
            amount=12500.0,
            timestamp=base_time,
            channel="internal",
        ),
    ]

    shared_identifiers = [
        SharedIdentifierLink(
            account_id_1="syndicate_acc_x",
            account_id_2="syndicate_acc_y",
            identifier_type="device_id",
            identifier_value="dev_compromised_99",
        )
    ]

    return TransactionGraphData(
        nodes=nodes,
        transactions=transactions,
        shared_identifiers=shared_identifiers,
    )
