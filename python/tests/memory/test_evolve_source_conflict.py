"""A stale trial cannot silently undo a successful local provenance enrollment."""
from orderguard_memory import Memory


TABLE = {"op": "add_table", "table": "bills", "key": ["vendor"], "columns": [
    {"name": "vendor", "type": "text"}, {"name": "amount", "type": "number"}]}
ADD = [{"op": "add_column", "table": "bills", "column": {"name": "memo", "type": "text"}}]


def score(mem):
    return {"new column": "memo" in mem.schema()["bills"]["columns"]}


def test_enable_during_trial_is_retained_and_next_filing_has_its_source():
    mem = Memory()
    mem.db.execute("DROP TABLE cell_sources_v1")  # fixture: simulate unopened legacy schema in RAM
    mem.apply([TABLE])
    mem.add("old", "2030-01-01", "bill", "fixture", "old fee", "Acme owes USD 7.")
    old = mem.file("old", "bills", {"vendor": {"value": "Acme", "quote": "Acme"},
                                    "amount": {"value": 7, "quote": "USD 7"}})
    def enroll_while_old_copy_is_active(trial):
        assert not trial._cell_tracking()
        mem.enable_cell_sources()
        assert mem._cell_tracking()

    stale = mem.evolve(ADD, enroll_while_old_copy_is_active, score)
    assert not stale.accepted and "changed during" in stale.reason
    assert mem._cell_tracking() and "memo" not in mem.schema()["bills"]["columns"]
    assert mem.db.execute("SELECT count(*) FROM cell_sources_v1 WHERE row_id=?", (old,)).fetchone() == (0,)

    # A genuinely fresh rehearsal should still promote. It must preserve the
    # enrollment, but must not create attribution for the pre-enrollment row.
    assert mem.evolve(ADD, lambda _: None, score).accepted
    mem.add("new", "2030-01-02", "bill", "fixture", "new fee", "Acme owes USD 8.")
    new = mem.file("new", "bills", {"vendor": {"value": "Acme", "quote": "Acme"},
                                    "amount": {"value": 8, "quote": "USD 8"}})
    proven = mem.db.execute("SELECT source_id,attesting_row_id,source_field,start_byte,end_byte,span_status "
                            "FROM cell_sources_v1 WHERE row_id=? AND col='amount'", (new,)).fetchone()
    assert proven == ("new", new, "body", 10, 15, "exact")
    assert mem.get(proven[0])[proven[2]].encode()[proven[3]:proven[4]] == b"USD 8"
    assert mem.db.execute("SELECT count(*) FROM cell_sources_v1 WHERE row_id=?", (old,)).fetchone() == (0,)


def test_intervening_local_bookkeeping_without_a_new_filed_row_survives():
    mem = Memory(); mem.apply([TABLE])
    mem.add("note", "2030-01-01", "note", "fixture", "note", "Cannot file this yet.")
    stale = mem.evolve(ADD, lambda _: mem.leave_unfiled("note", "waiting for supporting records"), score)
    assert not stale.accepted
    assert mem.db.execute("SELECT * FROM unfiled WHERE source=?", ("note",)).fetchone() == (
        "note", "waiting for supporting records")
