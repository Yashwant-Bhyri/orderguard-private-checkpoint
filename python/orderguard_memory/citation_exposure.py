"""Record what the librarian actually rendered. Never look up a model's final citations."""
from __future__ import annotations
import json

class Exposure:
    def __init__(self):
        self.events = {}

    def add(self, value, kind, turn, **details):
        if not isinstance(value,str) and not (type(value) is int and value>0):
            return
        records=self.events.setdefault((type(value),value),[])
        observation={"kind":kind,"turn":turn,**details}
        if observation not in records:
            records.append(observation)

    def document(self, doc, turn, *, opened, cap):
        self.add(doc["id"],"document_opened" if opened else "search_excerpt_shown",turn,
                 shown_body_characters=min(cap,len(doc["body"])),body_was_clipped=len(doc["body"])>cap)

    def cell(self, card, turn):
        # Only called if the entire card fit in the prompt. Metadata names and
        # a reopened exact span are different observations.
        self.add(card.get("row_id"),"filed_row_id_named",turn)
        self.add(card.get("row_version_source"),"row_source_named",turn)
        sid=(card.get("supplier") or {}).get("source_id")
        self.add(sid,"verified_cell_quote_shown" if card.get("status")=="exact_source" else "cell_supplier_named",turn)

    def sql(self, r, shown, turn):
        """Mark fully rendered source/row_id cells under the public query response schema.
        A model can alias an SQL constant as 'source': column names do not prove origins.
        Never search SQL text, prompts, arbitrary cell strings or unrendered/truncated parts.
        """
        columns,rows=r.get("columns"),r.get("rows")
        if not isinstance(columns,list) or not isinstance(rows,list):return
        def enc(x): return json.dumps(x,ensure_ascii=False)
        prefix=enc({"columns":columns})[:-1]+', "rows": ['
        if not shown.startswith(prefix):return
        pos=len(prefix)
        for i,row in enumerate(rows):
            head=", [" if i else "["
            if not shown.startswith(head,pos) or len(row)!=len(columns):return
            pos+=len(head)
            for j,(name,value) in enumerate(zip(columns,row)):
                if j:
                    if not shown.startswith(", ",pos):return
                    pos+=2
                token=enc(value)
                if not shown.startswith(token,pos):return
                pos+=len(token)
                # Delimiter confirms even a numeric prefix wasn't clipped mid-value.
                if shown[pos:pos+1] not in (",","]"):return
                if name=="source" and isinstance(value,str):
                    self.add(value,"sql_source_label_shown",turn)
                elif name=="row_id" and type(value) is int:
                    self.add(value,"sql_row_id_shown",turn)
            if not shown.startswith("]",pos):return
            pos+=1

    def audit(self, claimed, *, supplied, final=True):
        audit={"scope":"tool outputs rendered before this final answer; no source lookups on final claims",
               "semantic_support":"not_assessed","source_list":"not_supplied","claims":[]}
        if not final:audit["source_list"]="no_final_answer";return audit
        if not supplied:return audit
        if not isinstance(claimed,list):audit["source_list"]="malformed_non_list";return audit
        audit["source_list"]="provided" if claimed else "empty"
        for i,x in enumerate(claimed):
            if not isinstance(x,str) and not (type(x) is int and x>0):
                audit["claims"].append({"index":i,"exposure":"unsupported_citation_shape","observations":[]})
                continue
            events=self.events.get((type(x),x),[])
            # Document content is stronger than seeing an unverified identifier; it still needn't support the answer.
            if any(v["kind"] in {"document_opened","search_excerpt_shown","verified_cell_quote_shown"} for v in events):
                label="source_content_shown"
            elif events:label="identifier_only"
            else: label="not_observed_in_tracked_tool_evidence"
            audit["claims"].append({"index":i,"claimed":x,"exposure":label,"observations":events.copy()})
        return audit
