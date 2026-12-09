import pytest

from orderguard_memory.locator import LocatorError, SourceSpan


def test_unicode_offsets_and_repeated_quote_are_pinned_to_the_chosen_occurrence():
    text = "é | é | é"
    p = SourceSpan.pin("s1", "body", text, 5, 7)
    assert p.resolve("s1", "body", text) == "é"
    assert (p.start_byte, p.end_byte) == (5, 7)


@pytest.mark.parametrize("start,end", [(-1, 2), (0, 0), (0, 3), (0, 1), (1, 2), (False, 2), (0.0, 2)])
def test_invalid_or_mid_codepoint_ranges_fail(start, end):
    with pytest.raises(LocatorError):
        SourceSpan.pin("s1", "body", "é", start, end)


@pytest.mark.parametrize("source,field,text", [
    ("s2", "body", "é!"), ("s1", "title", "é!"),
    ("s1", "body", "é?"), ("s1", "body", "e\u0301!"),
])
def test_exact_run_cannot_retarget_other_sources_fields_or_revisions(source, field, text):
    p = SourceSpan.pin("s1", "body", "é!", 0, 2)
    with pytest.raises(LocatorError):
        p.resolve(source, field, text)
