// Native, synthetic-only parity gate. This test rechecks out-of-band fixture proofs
// against receiver exports; a successful proof recheck is never an authority grant.
import assert from 'node:assert/strict';
import { generateKeyPairSync, sign } from 'node:crypto';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';

import { ReceiverCore } from '../../receiver/core/receiver-core.ts';
import { SignedPaperPolicy } from '../../receiver/core/paper-policy.ts';
import { exportLedger } from '../../receiver/core/ledger-files.ts';

const PURPOSE = 'orderguard.paper-draft-activation.v1';
const ACCEPTED_AT = Date.parse('2026-12-07T05:00:00.000Z');
const ACCOUNT_ID = 'synthetic-account-A';
const PARENT_SCOPE = {
  symbols: ['AAPL'],
  sides: ['buy'],
  maxOrderNotionalUsd: 10000,
  maxDailyNotionalUsd: 20000,
  priceBandPct: 5,
  expiresAt: '2030-01-01T00:00:00.000Z',
  referencePrices: { AAPL: 222.7 },
};
const CHILD_DRAFT = { ...PARENT_SCOPE, maxOrderNotionalUsd: 500, expiresAt: '2028-01-01T00:00:00.000Z' };

function publicKeyBase64(keyPair) {
  const x = keyPair.publicKey.export({ format: 'jwk' }).x;
  return Buffer.from(x, 'base64url').toString('base64');
}

function signedProof(body, privateKey) {
  const bytes = Buffer.from(JSON.stringify(body), 'utf8');
  return { payload: bytes.toString('base64'), signature: sign(null, bytes, privateKey).toString('base64') };
}

function stateFromExport(snapshot) {
  return JSON.parse(snapshot.meta.paper_policy);
}

function activationPayloads(snapshot) {
  return snapshot.events
    .filter((event) => event.type === 'policy_activated')
    .map((event) => JSON.parse(event.payload));
}

function unavailable(reason) {
  return { result: 'UNAVAILABLE', reason, authorityAvailable: false };
}

/** Test-only, read-only proof association using the receiver's existing verifier. */
function recheckOutOfBand(snapshot, { parentProof, activationProof, ownerPublicKey, expectedAccountId }) {
  if (!snapshot || snapshot.format !== 'orderguard-ledger-export/1' || snapshot.verification?.ok !== true) {
    return unavailable('export_or_native_integrity_result_missing');
  }
  if (snapshot.meta?.mandate_id !== expectedAccountId) return unavailable('account_scope_mismatch');

  const policy = stateFromExport(snapshot);
  let signedParent;
  try {
    if (!parentProof) return unavailable('parent_proof_missing');
    signedParent = new SignedPaperPolicy(parentProof, ownerPublicKey);
  } catch {
    return unavailable('parent_signature_invalid');
  }
  if (signedParent.parentId !== policy.parentId) {
    return unavailable('parent_proof_identity_mismatch');
  }

  const activations = activationPayloads(snapshot);
  if (policy.revision !== activations.length) return unavailable('activation_count_mismatch');
  if (policy.revision === 0) {
    if (policy.activeId !== policy.parentId || activations.length !== 0) return unavailable('parent_only_state_inconsistent');
    if (!assertScopeEqual(signedParent.parent, policy.scope)) return unavailable('parent_proof_scope_mismatch');
    if (activationProof) return unavailable('unexpected_activation_proof_for_parent_only_state');
    return { result: 'PARENT_PROOF_RECHECKED_TEST_ONLY', authorityAvailable: false };
  }

  const last = activations.at(-1);
  if (!last || last.parentId !== policy.parentId || last.activeId !== policy.activeId
      || !Number.isSafeInteger(last.revision) || last.revision !== policy.revision
      || typeof last.authorizationDigest !== 'string'
      || policy.activeId !== last.authorizationDigest.slice(0, 16)) {
    return unavailable('activation_digest_or_revision_mismatch');
  }
  if (!activationProof) return unavailable('activation_proof_missing');

  let action;
  try {
    action = signedParent.authorization(activationProof, policy, PURPOSE, last.authorizationDigest);
  } catch {
    return unavailable('activation_signature_or_scope_binding_invalid');
  }
  if (!action.replay || action.digest !== last.authorizationDigest) {
    return unavailable('activation_proof_digest_mismatch');
  }
  try {
    const reconstructed = signedParent.containedDraft(action.body.draft, ACCEPTED_AT);
    if (!assertScopeEqual(reconstructed, policy.scope)) return unavailable('activation_scope_mismatch');
  } catch {
    return unavailable('activation_draft_invalid_at_fixture_time');
  }
  return { result: 'CHILD_PROOF_RECHECKED_TEST_ONLY', authorityAvailable: false };
}

function assertScopeEqual(left, right) {
  try {
    assert.deepStrictEqual(left, right);
    return true;
  } catch {
    return false;
  }
}

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

async function makeFixture() {
  const dir = mkdtempSync(join(tmpdir(), 'og-r22-native-parity-'));
  const ledgerPath = join(dir, 'synthetic-paper.sqlite');
  const owner = generateKeyPairSync('ed25519');
  const ownerPublicKey = publicKeyBase64(owner);
  const parentProof = signedProof(PARENT_SCOPE, owner.privateKey);
  const signedParent = new SignedPaperPolicy(parentProof, ownerPublicKey);
  const core = new ReceiverCore({
    ledgerPath,
    mandateId: ACCOUNT_ID,
    mandate: PARENT_SCOPE,
    signedPolicy: signedParent,
    authority: { isActive: async () => true },
    now: () => ACCEPTED_AT,
    fast: true,
  });

  try {
    const parentOnly = exportLedger(ledgerPath, () => new Date(ACCEPTED_AT));
    const original = core.policy();
    const activationBody = {
      purpose: PURPOSE,
      parentId: original.parentId,
      ledgerId: original.ledgerId,
      revision: original.revision,
      draft: CHILD_DRAFT,
    };
    const activationProof = signedProof(activationBody, owner.privateKey);
    const activated = await core.activatePolicy(activationProof);
    assert.equal(activated.policy.revision, 1);
    core.restart();
    assert.deepStrictEqual(core.policy(), activated.policy);
    core.close();

    const child = exportLedger(ledgerPath, () => new Date(ACCEPTED_AT));
    return {
      dir,
      ownerPrivateKey: owner.privateKey,
      ownerPublicKey,
      parentProof,
      activationBody,
      activationProof,
      parentOnly,
      child,
      done: () => rmSync(dir, { recursive: true, force: true }),
    };
  } catch (error) {
    try { core.close(); } catch { /* core may already be closed */ }
    rmSync(dir, { recursive: true, force: true });
    throw error;
  }
}

test('native receiver export proofs recheck read-only and remain non-authoritative', async (t) => {
  const fixture = await makeFixture();
  try {
    const { parentOnly, child, ownerPublicKey, parentProof, activationProof } = fixture;

    await t.test('parent-only export verifies only with the supplied parent proof', () => {
      assert.equal(parentOnly.verification.ok, true);
      const state = stateFromExport(parentOnly);
      assert.equal(state.revision, 0);
      assert.equal(state.activeId, state.parentId);
      assert.equal(parentOnly.events.filter((event) => event.type === 'policy_activated').length, 0);
      assert.equal(JSON.stringify(parentOnly).includes(parentProof.signature), false);
      const checked = recheckOutOfBand(parentOnly, {
        parentProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      });
      assert.deepStrictEqual(checked, { result: 'PARENT_PROOF_RECHECKED_TEST_ONLY', authorityAvailable: false });
      assert.equal(recheckOutOfBand(parentOnly, {
        parentProof: undefined, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      }).result, 'UNAVAILABLE');
    });

    await t.test('child export binds proof digest, account tag, ledger, revision, and exact scope', () => {
      assert.equal(child.verification.ok, true);
      assert.equal(child.meta.mandate_id, ACCOUNT_ID);
      assert.equal(child.orders.length, 0);
      assert.equal(JSON.stringify(child).includes(parentProof.signature), false);
      assert.equal(JSON.stringify(child).includes(activationProof.signature), false);
      const checked = recheckOutOfBand(child, {
        parentProof, activationProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      });
      assert.deepStrictEqual(checked, { result: 'CHILD_PROOF_RECHECKED_TEST_ONLY', authorityAvailable: false });
      const state = stateFromExport(child);
      const activation = activationPayloads(child).at(-1);
      assert.equal(state.ledgerId, fixture.activationBody.ledgerId);
      assert.equal(state.parentId, fixture.activationBody.parentId);
      assert.equal(state.revision, fixture.activationBody.revision + 1);
      assert.equal(state.activeId, activation.authorizationDigest.slice(0, 16));
      assert.deepStrictEqual(state.scope, CHILD_DRAFT);
    });

    await t.test('wrong parent owner is unavailable', () => {
      const stranger = generateKeyPairSync('ed25519');
      const wrongParent = signedProof(PARENT_SCOPE, stranger.privateKey);
      assert.equal(recheckOutOfBand(child, {
        parentProof: wrongParent, activationProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      }).result, 'UNAVAILABLE');
    });

    await t.test('wrong activation owner is unavailable', () => {
      const stranger = generateKeyPairSync('ed25519');
      const wrongActivation = signedProof(fixture.activationBody, stranger.privateKey);
      assert.equal(recheckOutOfBand(child, {
        parentProof, activationProof: wrongActivation, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      }).reason, 'activation_signature_or_scope_binding_invalid');
    });

    await t.test('wrong account, ledger, or revision is unavailable', () => {
      const wrongAccount = recheckOutOfBand(child, {
        parentProof, activationProof, ownerPublicKey, expectedAccountId: 'synthetic-account-B',
      });
      assert.equal(wrongAccount.reason, 'account_scope_mismatch');

      const wrongLedgerBody = { ...fixture.activationBody, ledgerId: 'synthetic-other-ledger' };
      const wrongLedgerProof = signedProof(wrongLedgerBody, generateFixturePrivateKey(fixture));
      const wrongLedger = recheckOutOfBand(child, {
        parentProof, activationProof: wrongLedgerProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      });
      assert.equal(wrongLedger.result, 'UNAVAILABLE');

      const wrongRevisionBody = { ...fixture.activationBody, revision: 7 };
      const wrongRevisionProof = signedProof(wrongRevisionBody, generateFixturePrivateKey(fixture));
      const wrongRevision = recheckOutOfBand(child, {
        parentProof, activationProof: wrongRevisionProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      });
      assert.equal(wrongRevision.result, 'UNAVAILABLE');

      const wrongActionBody = { ...fixture.activationBody, purpose: 'orderguard.other-action.v1' };
      const wrongActionProof = signedProof(wrongActionBody, generateFixturePrivateKey(fixture));
      const wrongAction = recheckOutOfBand(child, {
        parentProof, activationProof: wrongActionProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      });
      assert.equal(wrongAction.reason, 'activation_signature_or_scope_binding_invalid');
    });

    await t.test('different validly signed child proof cannot match the stored digest or scope', () => {
      const mismatchedBody = {
        ...fixture.activationBody,
        draft: { ...CHILD_DRAFT, maxOrderNotionalUsd: 400 },
      };
      const mismatchedProof = signedProof(mismatchedBody, generateFixturePrivateKey(fixture));
      assert.equal(recheckOutOfBand(child, {
        parentProof, activationProof: mismatchedProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      }).result, 'UNAVAILABLE');
    });

    await t.test('tampered exported scope and missing activation proof remain unavailable', () => {
      const missingProof = recheckOutOfBand(child, {
        parentProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      });
      assert.equal(missingProof.reason, 'activation_proof_missing');

      const tampered = clone(child);
      const state = stateFromExport(tampered);
      state.scope.maxOrderNotionalUsd = 401;
      tampered.meta.paper_policy = JSON.stringify(state);
      const checked = recheckOutOfBand(tampered, {
        parentProof, activationProof, ownerPublicKey, expectedAccountId: ACCOUNT_ID,
      });
      assert.equal(checked.result, 'UNAVAILABLE');
    });
  } finally {
    fixture.done();
  }
});

// The private key is retained only in this in-memory test fixture so negative cases
// can be signed independently while all keys remain synthetic and ephemeral.
function generateFixturePrivateKey(fixture) {
  return fixture.ownerPrivateKey;
}
