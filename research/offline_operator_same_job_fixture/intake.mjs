import { readFileSync } from "node:fs";
import { createOperatorIntake } from "../offline_operator_wire/browser_intake.mjs";

let rendered = [];
const target = {
  ownerDocument: { createElement: tag => ({ tag, textContent: "" }) },
  replaceChildren(...nodes) { rendered = nodes.map(n => ({ ...n })); },
};
// Test-only stdin comes from the allowlisted projection, never the private pair.
createOperatorIntake(target).begin()(readFileSync(0), 0);
if (rendered.map(n => n.tag).join(",") !== "p,p,pre,pre") process.exit(2);
process.stdout.write(rendered.map(n => n.textContent).join("\n") + "\n");
