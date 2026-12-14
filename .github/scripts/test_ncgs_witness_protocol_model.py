import hashlib
import json
import unittest

from ncgs_witness_protocol_model import (
    EventIdConflict,
    ExternalAnchor,
    LocalProjection,
    LocalProjectionConflict,
    StaleWitnessHead,
    WitnessEntry,
    WitnessIntegrityError,
    WitnessLog,
    WitnessProtocolError,
    WitnessUnavailable,
)


STREAM = "NAGAPLAS-CGF-001@0.3.2"


def make_event(event_id, sequence, previous_hash):
    event_hash = hashlib.sha256(
        f"model-event:{event_id}:{sequence}:{previous_hash}".encode("utf-8")
    ).hexdigest()
    value = {
        "event_id": event_id,
        "sequence": sequence,
        "previous_event_hash": previous_hash,
        "event_hash": event_hash,
    }
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return raw, value


def append_committed(local, witness, event_id):
    raw, event = make_event(event_id, witness.sequence + 1, witness.head_hash)
    local.prepare(raw)
    receipt = witness.append(raw, witness.sequence, witness.head_hash)
    local.finalize(receipt, raw)
    return raw, receipt


class WitnessProtocolModelTests(unittest.TestCase):
    def setUp(self):
        self.witness = WitnessLog(STREAM)
        self.local = LocalProjection(STREAM)

    def test_prepare_does_not_commit_lifecycle_event(self):
        raw, _ = make_event("evt-1", 1, None)
        self.local.prepare(raw)
        self.assertEqual(self.local.sequence, 0)
        self.assertEqual(self.witness.sequence, 0)
        self.assertEqual(self.local.pending_ids, ("evt-1",))

    def test_witness_append_is_the_commit_linearization_point(self):
        raw, _ = make_event("evt-1", 1, None)
        self.local.prepare(raw)
        receipt = self.witness.append(raw, 0, None)
        self.assertEqual(self.witness.sequence, 1)
        self.assertEqual(self.local.sequence, 0)
        self.local.finalize(receipt, raw)
        self.assertEqual(self.local.sequence, 1)

    def test_crash_after_local_prepare_recovers_as_uncommitted_pending(self):
        raw, _ = make_event("evt-1", 1, None)
        self.local.prepare(raw)
        recovered = LocalProjection(STREAM)
        recovered.prepare(raw)
        result = recovered.recover(self.witness)
        self.assertEqual(result.status, "PENDING_UNCOMMITTED")
        self.assertEqual(recovered.sequence, 0)
        self.assertEqual(recovered.pending_ids, ("evt-1",))

    def test_prepared_event_can_be_retried_after_restart(self):
        raw, _ = make_event("evt-1", 1, None)
        self.local.prepare(raw)
        receipt = self.witness.append(raw, 0, None)
        recovered = LocalProjection(STREAM)
        recovered.prepare(raw)
        result = recovered.recover(self.witness)
        self.assertEqual(result.status, "RECOVERED")
        self.assertEqual(recovered.sequence, 1)
        self.assertEqual(recovered.committed[0].raw_event, raw)

    def test_crash_after_witness_commit_before_local_ack_is_replayed(self):
        raw, _ = make_event("evt-1", 1, None)
        self.local.prepare(raw)
        self.witness.append(raw, 0, None)
        result = self.local.recover(self.witness)
        self.assertEqual(result.status, "RECOVERED")
        self.assertEqual(result.replayed, 1)
        self.assertEqual(self.local.committed[0].raw_event, raw)

    def test_lost_witness_response_retry_returns_same_receipt(self):
        raw, _ = make_event("evt-1", 1, None)
        first = self.witness.append(raw, 0, None)
        retry = self.witness.append(raw, 0, None)
        self.assertEqual(first, retry)
        self.assertEqual(self.witness.sequence, 1)

    def test_event_id_reuse_with_different_raw_bytes_is_rejected(self):
        raw, event = make_event("evt-1", 1, None)
        self.witness.append(raw, 0, None)
        altered = json.dumps(event, sort_keys=True, indent=2).encode("utf-8")
        with self.assertRaises(EventIdConflict):
            self.witness.append(altered, 0, None)

    def test_two_writers_for_same_head_only_one_wins(self):
        first, _ = make_event("evt-a", 1, None)
        second, _ = make_event("evt-b", 1, None)
        self.witness.append(first, 0, None)
        with self.assertRaises(StaleWitnessHead):
            self.witness.append(second, 0, None)
        self.assertEqual(self.witness.sequence, 1)

    def test_sequence_gap_is_rejected(self):
        raw, _ = make_event("evt-2", 2, None)
        with self.assertRaises(WitnessProtocolError):
            self.witness.append(raw, 0, None)

    def test_wrong_previous_hash_is_rejected(self):
        raw, _ = make_event("evt-1", 1, "wrong")
        with self.assertRaises(WitnessProtocolError):
            self.witness.append(raw, 0, None)

    def test_witness_preserves_exact_event_bytes(self):
        raw, _ = make_event("evt-1", 1, None)
        receipt = self.witness.append(raw, 0, None)
        entry = self.witness.entries[0]
        self.assertEqual(entry.raw_event, raw)
        self.assertEqual(entry.raw_sha256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(receipt.raw_sha256, entry.raw_sha256)

    def test_recovery_replays_multiple_witness_events(self):
        append_committed(self.local, self.witness, "evt-1")
        append_committed(self.local, self.witness, "evt-2")
        append_committed(self.local, self.witness, "evt-3")
        empty = LocalProjection(STREAM)
        result = empty.recover(self.witness)
        self.assertEqual(result.replayed, 3)
        self.assertEqual(empty.sequence, 3)

    def test_local_database_loss_is_recoverable_from_witness_payloads(self):
        append_committed(self.local, self.witness, "evt-1")
        append_committed(self.local, self.witness, "evt-2")
        replacement = LocalProjection(STREAM)
        result = replacement.recover(self.witness)
        self.assertEqual(result.status, "RECOVERED")
        self.assertEqual(tuple(x.raw_event for x in replacement.committed),
                         tuple(x.raw_event for x in self.witness.entries))

    def test_local_prefix_mismatch_is_quarantined(self):
        raw_a, _ = make_event("evt-a", 1, None)
        raw_b, _ = make_event("evt-b", 1, None)
        self.witness.append(raw_b, 0, None)
        other = WitnessLog(STREAM)
        receipt_a = other.append(raw_a, 0, None)
        local_other = LocalProjection(STREAM)
        local_other.prepare(raw_a)
        local_other.finalize(receipt_a, raw_a)
        with self.assertRaises(LocalProjectionConflict):
            local_other.recover(self.witness)
        self.assertTrue(local_other.quarantined)

    def test_local_projection_ahead_of_witness_is_quarantined(self):
        raw, _ = make_event("evt-1", 1, None)
        other = WitnessLog(STREAM)
        other.append(raw, 0, None)
        local = LocalProjection(STREAM)
        local.inject_local_entry_for_test(other.entries[0])
        with self.assertRaises(LocalProjectionConflict):
            local.recover(self.witness)
        self.assertTrue(local.quarantined)

    def test_conflicting_pending_event_is_quarantined_while_witness_wins(self):
        pending, _ = make_event("evt-pending", 1, None)
        committed, _ = make_event("evt-committed", 1, None)
        self.local.prepare(pending)
        self.witness.append(committed, 0, None)
        result = self.local.recover(self.witness)
        self.assertEqual(result.status, "RECOVERED_WITH_QUARANTINE")
        self.assertEqual(self.local.committed[0].raw_event, committed)
        self.assertEqual(result.quarantined_pending, ("evt-pending",))

    def test_witness_unavailability_fails_closed(self):
        raw, _ = make_event("evt-1", 1, None)
        self.local.prepare(raw)
        self.witness.available = False
        with self.assertRaises(WitnessUnavailable):
            self.witness.append(raw, 0, None)
        self.assertEqual(self.local.sequence, 0)

    def test_external_anchor_detects_witness_rollback(self):
        append_committed(self.local, self.witness, "evt-1")
        append_committed(self.local, self.witness, "evt-2")
        anchor = ExternalAnchor(STREAM, self.witness.sequence, self.witness.head_hash)
        self.witness.restore_snapshot_for_test(self.witness.entries[:1])
        with self.assertRaises(WitnessIntegrityError):
            anchor.verify(self.witness)

    def test_witness_chain_verifies_sequence_hash_link_and_payload_digest(self):
        append_committed(self.local, self.witness, "evt-1")
        append_committed(self.local, self.witness, "evt-2")
        self.witness.verify()
        from dataclasses import replace
        corrupted = replace(self.witness.entries[0], raw_sha256="0" * 64)
        self.witness.restore_snapshot_for_test((corrupted,) + self.witness.entries[1:])
        with self.assertRaises(WitnessIntegrityError):
            self.witness.verify()

    def test_witness_rejects_duplicate_json_keys(self):
        raw = b'{"event_id":"evt-1","event_id":"evt-x","sequence":1,"previous_event_hash":null,"event_hash":"x"}'
        with self.assertRaises(WitnessProtocolError):
            self.witness.append(raw, 0, None)

    def test_witness_verify_rejects_duplicate_event_ids_in_stored_log(self):
        first_raw, first = make_event("evt-1", 1, None)
        self.witness.append(first_raw, 0, None)
        second_raw, second = make_event("evt-1", 2, first["event_hash"])
        duplicate = WitnessEntry(
            STREAM, 2, "evt-1", second["event_hash"], first["event_hash"],
            second_raw, hashlib.sha256(second_raw).hexdigest(), 2
        )
        self.witness.restore_snapshot_for_test(self.witness.entries + (duplicate,))
        with self.assertRaises(WitnessIntegrityError):
            self.witness.verify()


if __name__ == "__main__":
    unittest.main(verbosity=2)
