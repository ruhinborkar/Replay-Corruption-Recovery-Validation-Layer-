
import hashlib
import json

from datetime import datetime, UTC
from typing import Dict, Any, List


class ReplayHashValidator:

    """
    Deterministic Replay Validation Layer

    Responsibilities:
    - Deterministic replay hashing
    - Replay equality verification
    - Trace continuity validation
    - Operational state comparison
    - Replay mismatch detection
    """

    REQUIRED_FIELDS = [
        "trace_id",
        "sequence",
        "output",
        "operational_state"
    ]

    def __init__(self):

        self.validation_timestamp = (
            datetime.now(UTC).isoformat()
        )

    # ==========================================================
    # Deterministic SHA256 Hash Generator
    # ==========================================================
    def _generate_sha256_hash(
        self,
        payload: Any
    ) -> str:

        serialized_payload = json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":")
        )

        return hashlib.sha256(
            serialized_payload.encode()
        ).hexdigest()

    # ==========================================================
    # Schema Integrity Validation
    # ==========================================================
    def validate_schema_integrity(
        self,
        replay_payload: Dict[str, Any]
    ) -> List[str]:

        schema_failures = []

        for field in self.REQUIRED_FIELDS:

            if field not in replay_payload:

                schema_failures.append(
                    f"MISSING_REQUIRED_FIELD::{field}"
                )

        return schema_failures

    # ==========================================================
    # Deterministic Replay Signature
    # ==========================================================
    def generate_replay_signature(
        self,
        replay_payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        sequence_hash = (
            self._generate_sha256_hash(
                replay_payload["sequence"]
            )
        )

        output_hash = (
            self._generate_sha256_hash(
                replay_payload["output"]
            )
        )

        return {

            "trace_id":
                replay_payload["trace_id"],

            "sequence_hash":
                sequence_hash,

            "output_hash":
                output_hash,

            "verification_status":
                "SIGNATURE_GENERATED"
        }

    # ==========================================================
    # Replay Equality Verification
    # ==========================================================
    def compare_replay_execution(
        self,
        original_run: Dict[str, Any],
        replay_run: Dict[str, Any]
    ) -> Dict[str, Any]:

        validation_failures = []

        schema_validation_failures = (
            self.validate_schema_integrity(
                replay_run
            )
        )

        validation_failures.extend(
            schema_validation_failures
        )

        # Stop deterministic replay validation
        # if mandatory fields are missing
        if schema_validation_failures:

            return {

                "validation_timestamp":
                    self.validation_timestamp,

                "trace_id":
                    replay_run.get(
                        "trace_id",
                        "UNKNOWN_TRACE"
                    ),

                "sequence_hash":
                    "UNAVAILABLE",

                "output_hash":
                    "UNAVAILABLE",

                "verification_status":
                    "REPLAY FAILURE DETECTED",

                "integrity_state":
                    "COMPROMISED",

                "validation_failures":
                    validation_failures,

                "immutable_lineage_tracking":
                    True,

                "deterministic_validation":
                    True
            }

        original_signature = (
            self.generate_replay_signature(
                original_run
            )
        )

        replay_signature = (
            self.generate_replay_signature(
                replay_run
            )
        )

        # ======================================================
        # Trace Continuity Validation
        # ======================================================
        if (
            original_run["trace_id"]
            != replay_run["trace_id"]
        ):

            validation_failures.append(
                "TRACE_CONTINUITY_BROKEN"
            )

        # ======================================================
        # Sequence Equality Validation
        # ======================================================
        if (
            original_run["sequence"]
            != replay_run["sequence"]
        ):

            validation_failures.append(
                "SEQUENCE_MUTATION_DETECTED"
            )

        # ======================================================
        # Output Equality Validation
        # ======================================================
        if (
            original_run["output"]
            != replay_run["output"]
        ):

            validation_failures.append(
                "OUTPUT_STATE_DIVERGENCE"
            )

        # ======================================================
        # Operational State Equality Validation
        # ======================================================
        if (
            original_run["operational_state"]
            != replay_run["operational_state"]
        ):

            validation_failures.append(
                "OPERATIONAL_STATE_MISMATCH"
            )

        # ======================================================
        # Sequence Hash Validation
        # ======================================================
        if (
            original_signature["sequence_hash"]
            != replay_signature["sequence_hash"]
        ):

            validation_failures.append(
                "SEQUENCE_HASH_MISMATCH"
            )

        # ======================================================
        # Output Hash Validation
        # ======================================================
        if (
            original_signature["output_hash"]
            != replay_signature["output_hash"]
        ):

            validation_failures.append(
                "OUTPUT_HASH_MISMATCH"
            )

        verification_status = (
            "REPLAY FAILURE DETECTED"
            if validation_failures
            else "REPLAY VERIFIED"
        )

        integrity_state = (
            "COMPROMISED"
            if validation_failures
            else "VERIFIED"
        )

        return {

            "validation_timestamp":
                self.validation_timestamp,

            "trace_id":
                replay_signature["trace_id"],

            "sequence_hash":
                replay_signature["sequence_hash"],

            "output_hash":
                replay_signature["output_hash"],

            "verification_status":
                verification_status,

            "integrity_state":
                integrity_state,

            "validation_failures":
                validation_failures,

            "original_signature":
                original_signature,

            "replay_signature":
                replay_signature,

            "immutable_lineage_tracking":
                True,

            "deterministic_validation":
                True
        }


if __name__ == "__main__":

    validator = ReplayHashValidator()

    original_run = {

        "trace_id": "TRACE_1001",

        "sequence": [
            "SEQ_001",
            "SEQ_002",
            "SEQ_003"
        ],

        "output": {
            "processed_packets": 3,
            "processing_status": "SUCCESS"
        },

        "operational_state": {
            "node": "NODE_A",
            "pipeline_state": "COMPLETED"
        }
    }

    replay_run = {

        "trace_id": "TRACE_1001",

        "sequence": [
            "SEQ_001",
            "SEQ_002",
            "SEQ_003"
        ],

        "output": {
            "processed_packets": 3,
            "processing_status": "SUCCESS"
        },

        "operational_state": {
            "node": "NODE_A",
            "pipeline_state": "COMPLETED"
        }
    }

    validation_result = (
        validator.compare_replay_execution(
            original_run,
            replay_run
        )
    )

    print(
        json.dumps(
            validation_result,
            indent=4
        )
    )
