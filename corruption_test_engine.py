
import os
import copy
import json

from datetime import datetime, UTC
from typing import Dict, Any

from replay_hash_validator import ReplayHashValidator


class CorruptionTestEngine:

    """
    Deterministic Replay Corruption Engine

    Responsibilities:
    - Controlled corruption injection
    - Replay corruption validation
    - Deterministic replay rejection
    - Structured rejection logging
    """

    def __init__(self):

        self.replay_validator = (
            ReplayHashValidator()
        )

        self.corruption_validation_reports = []

        os.makedirs(
            "logs",
            exist_ok=True
        )

    # ==========================================================
    # Corruption Validation Report
    # ==========================================================
    def _build_corruption_validation_report(
        self,
        corruption_type: str,
        validation_result: Dict[str, Any]
    ) -> Dict[str, Any]:

        failure_reason = (
            validation_result[
                "validation_failures"
            ]
            if validation_result[
                "validation_failures"
            ]
            else ["NO_FAILURE_DETECTED"]
        )

        recovery_possible = (
            False
            if any(
                "MISSING_REQUIRED_FIELD"
                in failure
                for failure in failure_reason
            )
            else True
        )

        return {

            "corruption_type":
                corruption_type,

            "detection_status":
                validation_result[
                    "verification_status"
                ],

            "recovery_possible":
                recovery_possible,

            "failure_reason":
                failure_reason,

            "integrity_state":
                validation_result[
                    "integrity_state"
                ],

            "validation_timestamp":
                datetime.now(UTC).isoformat()
        }

    # ==========================================================
    # Reordered Packets
    # ==========================================================
    def inject_reordered_packets(
        self,
        replay_payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        corrupted_payload = copy.deepcopy(
            replay_payload
        )

        corrupted_payload["sequence"][1], corrupted_payload["sequence"][2] = (
            corrupted_payload["sequence"][2],
            corrupted_payload["sequence"][1]
        )

        return corrupted_payload

    # ==========================================================
    # Duplicate Packets
    # ==========================================================
    def inject_duplicate_packets(
        self,
        replay_payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        corrupted_payload = copy.deepcopy(
            replay_payload
        )

        corrupted_payload["sequence"].append(
            corrupted_payload["sequence"][-1]
        )

        return corrupted_payload

    # ==========================================================
    # Missing Packets
    # ==========================================================
    def inject_missing_packets(
        self,
        replay_payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        corrupted_payload = copy.deepcopy(
            replay_payload
        )

        corrupted_payload["sequence"].pop()

        return corrupted_payload

    # ==========================================================
    # Corrupted Trace ID
    # ==========================================================
    def inject_corrupted_trace_id(
        self,
        replay_payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        corrupted_payload = copy.deepcopy(
            replay_payload
        )

        corrupted_payload["trace_id"] = (
            "CORRUPTED_TRACE_ID"
        )

        return corrupted_payload

    # ==========================================================
    # Broken Sequence ID
    # ==========================================================
    def inject_broken_sequence_id(
        self,
        replay_payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        corrupted_payload = copy.deepcopy(
            replay_payload
        )

        corrupted_payload["sequence"][2] = (
            "BROKEN_SEQUENCE_ID"
        )

        return corrupted_payload

    # ==========================================================
    # Partial Replay Logs
    # ==========================================================
    def inject_partial_replay_logs(
        self,
        replay_payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        corrupted_payload = copy.deepcopy(
            replay_payload
        )

        del corrupted_payload["output"]

        return corrupted_payload

    # ==========================================================
    # Corruption Validation Execution
    # ==========================================================
    def execute_corruption_validation(
        self,
        original_payload: Dict[str, Any],
        corrupted_payload: Dict[str, Any],
        corruption_type: str
    ) -> Dict[str, Any]:

        validation_result = (
            self.replay_validator.compare_replay_execution(
                original_payload,
                corrupted_payload
            )
        )

        corruption_validation_report = (
            self._build_corruption_validation_report(
                corruption_type,
                validation_result
            )
        )

        self.corruption_validation_reports.append(
            corruption_validation_report
        )

        return corruption_validation_report

    # ==========================================================
    # Export Structured Rejection Logs
    # ==========================================================
    def export_structured_rejection_logs(
        self
    ) -> None:

        with open(
            "logs/replay_corruption_test_logs.json",
            "w"
        ) as rejection_log_file:

            json.dump(
                self.corruption_validation_reports,
                rejection_log_file,
                indent=4
            )


if __name__ == "__main__":

    corruption_engine = (
        CorruptionTestEngine()
    )

    original_replay_payload = {

        "trace_id": "TRACE_1001",

        "sequence": [
            "SEQ_001",
            "SEQ_002",
            "SEQ_003",
            "SEQ_004"
        ],

        "output": {
            "processed_packets": 4,
            "processing_status": "SUCCESS"
        },

        "operational_state": {
            "node": "NODE_A",
            "pipeline_state": "COMPLETED"
        }
    }

    corruption_scenarios = [

        (
            "REORDERED_PACKETS",
            corruption_engine.inject_reordered_packets(
                original_replay_payload
            )
        ),

        (
            "DUPLICATE_PACKETS",
            corruption_engine.inject_duplicate_packets(
                original_replay_payload
            )
        ),

        (
            "MISSING_PACKETS",
            corruption_engine.inject_missing_packets(
                original_replay_payload
            )
        ),

        (
            "CORRUPTED_TRACE_ID",
            corruption_engine.inject_corrupted_trace_id(
                original_replay_payload
            )
        ),

        (
            "BROKEN_SEQUENCE_ID",
            corruption_engine.inject_broken_sequence_id(
                original_replay_payload
            )
        ),

        (
            "PARTIAL_REPLAY_LOGS",
            corruption_engine.inject_partial_replay_logs(
                original_replay_payload
            )
        )
    ]

    for (
        corruption_type,
        corrupted_payload
    ) in corruption_scenarios:

        corruption_validation_result = (
            corruption_engine.execute_corruption_validation(
                original_replay_payload,
                corrupted_payload,
                corruption_type
            )
        )

        print(
            json.dumps(
                corruption_validation_result,
                indent=4
            )
        )

    corruption_engine.export_structured_rejection_logs()

    print(
        "\nDETERMINISTIC CORRUPTION VALIDATION COMPLETED"
    )
