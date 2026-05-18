
import json
import os

from datetime import datetime, UTC
from typing import Dict, Any

from replay_hash_validator import ReplayHashValidator


class RecoveryValidator:

    """
    Recovery & Observability Layer

    Responsibilities:
    - Replay recovery validation
    - Sequence continuity verification
    - Mutation detection
    - Observability reporting
    - Final convergence reporting
    """

    def __init__(self):

        self.replay_validator = (
            ReplayHashValidator()
        )

        os.makedirs(
            "observability",
            exist_ok=True
        )

    # ==========================================================
    # Replay Recovery Validation
    # ==========================================================
    def validate_replay_recovery(
        self,
        original_payload: Dict[str, Any],
        recovered_payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        validation_result = (
            self.replay_validator.compare_replay_execution(
                original_payload,
                recovered_payload
            )
        )

        replay_resumes_correctly = (
            validation_result[
                "verification_status"
            ] == "REPLAY VERIFIED"
        )

        sequence_continuity_preserved = (
            "SEQUENCE_MUTATION_DETECTED"
            not in validation_result[
                "validation_failures"
            ]
        )

        hidden_mutation_detected = (
            True
            if validation_result[
                "validation_failures"
            ]
            else False
        )

        observability_report = {

            "validation_timestamp":
                datetime.now(UTC).isoformat(),

            "trace_id":
                original_payload[
                    "trace_id"
                ],

            "replay_resumes_correctly":
                replay_resumes_correctly,

            "sequence_continuity_preserved":
                sequence_continuity_preserved,

            "hidden_mutation_detected":
                hidden_mutation_detected,

            "replay_mismatches":
                validation_result[
                    "validation_failures"
                ],

            "corruption_locations":
                (
                    validation_result[
                        "validation_failures"
                    ]
                    if validation_result[
                        "validation_failures"
                    ]
                    else ["NO_CORRUPTION_DETECTED"]
                ),

            "interrupted_execution_points":
                (
                    validation_result[
                        "validation_failures"
                    ]
                    if validation_result[
                        "validation_failures"
                    ]
                    else ["NO_INTERRUPTION_DETECTED"]
                ),

            "recovery_attempts":
                1,

            "validation_failures":
                validation_result[
                    "validation_failures"
                ],

            "recovery_validation":
                validation_result[
                    "verification_status"
                ]
        }

        return observability_report

    # ==========================================================
    # Final Convergence Report
    # ==========================================================
    def generate_final_convergence_report(
        self,
        observability_report: Dict[str, Any]
    ) -> Dict[str, Any]:

        validation_failures = (
            observability_report[
                "validation_failures"
            ]
        )

        final_status = (
            "SYSTEM_INTEGRITY_VERIFIED"
            if not validation_failures
            else "SYSTEM_INTEGRITY_COMPROMISED"
        )

        convergence_report = {

            "trace_integrity":
                (
                    "VERIFIED"
                    if not validation_failures
                    else "COMPROMISED"
                ),

            "replay_consistency":
                (
                    "CONSISTENT"
                    if observability_report[
                        "replay_resumes_correctly"
                    ]
                    else "INCONSISTENT"
                ),

            "schema_integrity":
                (
                    "VALID"
                    if not any(
                        "MISSING_REQUIRED_FIELD"
                        in failure
                        for failure in validation_failures
                    )
                    else "INVALID"
                ),

            "corruption_detection":
                (
                    "NO_CORRUPTION_DETECTED"
                    if not validation_failures
                    else "CORRUPTION_DETECTED"
                ),

            "recovery_validation":
                observability_report[
                    "recovery_validation"
                ],

            "final_status":
                final_status
        }

        return convergence_report

    # ==========================================================
    # Export Observability Report
    # ==========================================================
    def export_observability_report(
        self,
        observability_report: Dict[str, Any]
    ) -> None:

        with open(
            "observability/observability_report.json",
            "w"
        ) as observability_file:

            json.dump(
                observability_report,
                observability_file,
                indent=4
            )

    # ==========================================================
    # Export Final Convergence Report
    # ==========================================================
    def export_convergence_report(
        self,
        convergence_report: Dict[str, Any]
    ) -> None:

        with open(
            "observability/final_convergence_report.json",
            "w"
        ) as convergence_file:

            json.dump(
                convergence_report,
                convergence_file,
                indent=4
            )


if __name__ == "__main__":

    recovery_validator = (
        RecoveryValidator()
    )

    original_payload = {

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

    recovered_payload = {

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

    observability_report = (
        recovery_validator.validate_replay_recovery(
            original_payload,
            recovered_payload
        )
    )

    convergence_report = (
        recovery_validator.generate_final_convergence_report(
            observability_report
        )
    )

    print(
        "\nOBSERVABILITY REPORT\n"
    )

    print(
        json.dumps(
            observability_report,
            indent=4
        )
    )

    print(
        "\nFINAL CONVERGENCE REPORT\n"
    )

    print(
        json.dumps(
            convergence_report,
            indent=4
        )
    )

    recovery_validator.export_observability_report(
        observability_report
    )

    recovery_validator.export_convergence_report(
        convergence_report
    )

    print(
        "\nRECOVERY VALIDATION COMPLETED"
    )
