import { runJourney } from "./journey.mjs";

try {
  process.stdout.write(runJourney());
} catch {
  process.stderr.write("Synthetic walkthrough could not be verified.\n");
  process.exitCode = 1;
}
