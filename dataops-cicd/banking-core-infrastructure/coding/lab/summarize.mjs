import { readFile } from "node:fs/promises";
try {
  const text = await readFile(process.argv[2], "utf8");
  const lines = text.trim().split(/\r?\n/);
  const jobs = new Set();
  let errors = 0;
  for (const line of lines) {
    const fields = line.trim().split(/\s+/);
    if (fields.length !== 4 || !["OK", "ERROR"].includes(fields[2])) {
      throw new Error("Invalid record");
    }
    if (fields[2] === "ERROR") {
      errors++;
      jobs.add(fields[3]);
    }
  }
  console.log(`errors=${errors} affected_jobs=${jobs.size}`);
} catch (error) {
  console.error(error.message);
  process.exitCode = 2;
}
