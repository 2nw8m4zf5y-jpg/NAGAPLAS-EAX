import fs from "node:fs";

function assertUnicode(value) {
  for (let i = 0; i < value.length; i++) {
    const c = value.charCodeAt(i);
    if (c >= 0xD800 && c <= 0xDBFF) {
      if (i + 1 >= value.length) throw new Error("INVALID_UNICODE");
      const next = value.charCodeAt(i + 1);
      if (next < 0xDC00 || next > 0xDFFF) throw new Error("INVALID_UNICODE");
      i++;
    } else if (c >= 0xDC00 && c <= 0xDFFF) {
      throw new Error("INVALID_UNICODE");
    }
  }
}

function canonical(value) {
  if (value === null || typeof value === "boolean") return JSON.stringify(value);
  if (typeof value === "string") {
    assertUnicode(value);
    return JSON.stringify(value);
  }
  if (typeof value === "number") {
    if (!Number.isFinite(value)) throw new Error("NON_FINITE_NUMBER");
    return JSON.stringify(value);
  }
  if (Array.isArray(value)) return "[" + value.map(canonical).join(",") + "]";
  if (typeof value === "object") {
    const keys = Object.keys(value).sort();
    for (const key of keys) assertUnicode(key);
    return "{" + keys.map(key => JSON.stringify(key) + ":" + canonical(value[key])).join(",") + "}";
  }
  throw new Error("UNSUPPORTED_JSON_VALUE");
}

try {
  const input = JSON.parse(fs.readFileSync(0, "utf8"));
  process.stdout.write(canonical(input));
} catch (error) {
  process.stderr.write(String(error));
  process.exitCode = 2;
}
