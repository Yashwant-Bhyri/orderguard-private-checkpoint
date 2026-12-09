-- Install only on a new isolated paper file. Enrollment is policy, NOT a parallel economic ledger.
CREATE TABLE cap_pool(pool_id TEXT PRIMARY KEY,owner_id TEXT NOT NULL,account_id TEXT NOT NULL,epoch TEXT NOT NULL,day TEXT NOT NULL,currency TEXT NOT NULL CHECK(currency='USD'),cap_minor INTEGER NOT NULL CHECK(cap_minor>0),budget_key TEXT NOT NULL UNIQUE) STRICT;
CREATE TABLE cap_child(mandate_id TEXT PRIMARY KEY,caller_id TEXT NOT NULL UNIQUE,pool_id TEXT NOT NULL REFERENCES cap_pool,child_cap_minor INTEGER NOT NULL CHECK(child_cap_minor>0),order_cap_minor INTEGER NOT NULL CHECK(order_cap_minor>0),public_key TEXT NOT NULL) STRICT;
CREATE TABLE cap_request(original_id TEXT PRIMARY KEY,mandate_id TEXT NOT NULL REFERENCES cap_child,request_hash TEXT NOT NULL UNIQUE,order_hash TEXT NOT NULL,order_id TEXT NOT NULL UNIQUE,quantity INTEGER NOT NULL CHECK(quantity>0),price_minor INTEGER NOT NULL CHECK(price_minor>0),order_json TEXT NOT NULL, signed_request TEXT NOT NULL) STRICT;
CREATE TABLE cap_identity(enrollment_hash TEXT NOT NULL, signer_hash TEXT NOT NULL) STRICT;
CREATE VIEW cap_enrolled AS SELECT r.*, m.caller_id,m.child_cap_minor,m.order_cap_minor,p.* FROM cap_request r JOIN cap_child m USING(mandate_id) JOIN cap_pool p USING(pool_id);
CREATE TRIGGER cap_before_insert BEFORE INSERT ON paper_orders BEGIN
  SELECT CASE WHEN NOT EXISTS(SELECT 1 FROM cap_enrolled e
    WHERE e.original_id=NEW.idempotency_key AND e.order_id=NEW.order_id
    AND e.request_hash=NEW.intent_hash AND e.order_hash=NEW.order_hash AND e.order_json=NEW.order_json
    AND NEW.budget_key=e.budget_key AND NEW.budget_currency=e.currency AND NEW.cancelled=0
    AND strftime('%Y-%m-%d',NEW.created_at/1000,'unixepoch')=e.day
    AND NEW.budget_notional_minor=e.price_minor*e.quantity)
    THEN RAISE(ABORT,'cap:enrollment') END;
  SELECT CASE WHEN EXISTS(SELECT 1 FROM cap_enrolled e WHERE e.original_id=NEW.idempotency_key
    AND (NEW.budget_notional_minor>e.order_cap_minor OR NEW.budget_notional_minor>e.child_cap_minor-COALESCE(
      (SELECT SUM(o.budget_notional_minor) FROM paper_orders o JOIN cap_request r ON r.original_id=o.idempotency_key WHERE r.mandate_id=e.mandate_id),0)))
    THEN RAISE(ABORT,'cap:child') END;
  -- Independent bound on native maxNotionalUsd: weaker controls supplied by another caller cannot
  -- inflate cap_minor. There is deliberately no mutable secondary counter to diverge from paper_orders.
  SELECT CASE WHEN EXISTS(SELECT 1 FROM cap_enrolled e WHERE e.original_id=NEW.idempotency_key
    AND NEW.budget_notional_minor>e.cap_minor-COALESCE((SELECT SUM(budget_notional_minor) FROM paper_orders WHERE budget_key=e.budget_key AND budget_currency=e.currency),0))
    THEN RAISE(ABORT,'cap:parent') END;
END;
-- No cancellation/release, amendment or reclassification in this version; refuse unsafe changes.
CREATE TRIGGER cap_immutable_order BEFORE UPDATE ON paper_orders BEGIN SELECT RAISE(ABORT,'cap:immutable'); END;
CREATE TRIGGER cap_no_delete_order BEFORE DELETE ON paper_orders BEGIN SELECT RAISE(ABORT,'cap:immutable'); END;
