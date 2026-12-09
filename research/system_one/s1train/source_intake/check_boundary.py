"""Read-only witness of two existing interfaces, not a converter; all content is invented here."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

SYSTEM = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(SYSTEM), str(SYSTEM / 'work/T17'), str(SYSTEM / 's1train')]

from complete_targets import validate
from t17 import casebuild, loaders, registry


def check():
    # Real registry entries, deliberately NOT records from those sources.
    train, restricted = 'finqa', 'trail'
    assert registry.get(train).allows_training and not registry.get(restricted).allows_training
    phrase = 'The nursery has four paper boxes.'
    doc = casebuild.make_doc(doc_id='invented-desk-card', text=phrase)
    claim = casebuild.make_claim(text=phrase, source_doc=doc, quoted_span=phrase)
    case = casebuild.make_case(source_id=train, local_id='invented-for-intake-test',
                               claim=claim, group='invented-paper-station')
    label = casebuild.label_record(case_id=case.case_id, source_id=train, source_label='test-only',
                                  question_targets={'supported': 1}, finverify=None)
    with TemporaryDirectory() as td, patch.object(loaders, 'PUBLIC', Path(td)):
        base = Path(td); (base/'_index').mkdir()
        mf = base/'_index/summary.json'
        def manifest(allow_train):
            mf.write_text(json.dumps({'manifest': {train: {'training_allowed': allow_train},
                                                   restricted: {'training_allowed': True}}}), encoding='utf-8')
        manifest(True)
        dest = base/train/'converted'
        casebuild.write_jsonl(dest/'cases.jsonl', [casebuild.case_to_row(case)])
        casebuild.write_jsonl(dest/'cases.labels.jsonl', [label])
        [(loaded, paired)] = loaders.training_cases()
        assert loaded.case_id == case.case_id and loaded.provenance['public_source'] == paired['source_id'] == train
        def denied(source):
            try:
                loaders.load_cases(source, for_training=True)
            except loaders.LicenceError:
                return True
            return False
        assert denied(restricted)  # Even a non-authoritative "yes" on disk cannot overrule the registry.
        manifest(False)
        assert denied(train)  # Registry permission alone is also insufficient.

    # This is NOT a converted record. Ask the native C15 structural validator exactly what it checks.
    fake = {'messages': [{'role': 'user', 'content': 'How many boxes are on the invented desk card?'},
                         {'role': 'assistant', 'content': '{"boxes":4}'}]}
    assert validate(fake) == fake['messages']
    assert validate(dict(fake, source_id=restricted)) == validate(fake)
    return {'input': 'fabricated locally; real dataset rows read: 0',
            't17_one_enrolled_fake_case_and_sidecar_returned': True,
            't17_restricted_with_manifest_true': 'denied',
            't17_train_without_manifest_permission': 'denied',
            'c15_finite_conversation_structure': 'valid_with_or_without_source_tag',
            'c15_source_eligibility': 'not_measured',
            'tokenizer_target_eos': 'not_run', 'training_started': False}

if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
