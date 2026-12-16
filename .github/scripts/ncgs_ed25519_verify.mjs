#!/usr/bin/env node
import { createPublicKey, verify } from "node:crypto";
import { readFileSync } from "node:fs";
function decodeCanonical(value, label, expectedLength = null) {
  if (typeof value !== "string" ||
      !/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(value)) {
    throw new TypeError(label + "_BASE64_INVALID");
  }
  const bytes = Buffer.from(value, "base64");
  if (bytes.toString("base64") !== value) throw new TypeError(label + "_BASE64_NONCANONICAL");
  if (expectedLength !== null && bytes.length !== expectedLength) throw new TypeError(label + "_LENGTH_INVALID");
  return bytes;
}
try {
  const request = JSON.parse(readFileSync(0, "utf8"));
  const payload = decodeCanonical(request.payload_b64, "PAYLOAD");
  const rawPublicKey = decodeCanonical(request.public_key_b64, "PUBLIC_KEY", 32);
  const signature = decodeCanonical(request.signature_b64, "SIGNATURE", 64);
  const spkiPrefix = Buffer.from("302a300506032b6570032100", "hex");
  const publicKey = createPublicKey({ key: Buffer.concat([spkiPrefix, rawPublicKey]), format: "der", type: "spki" });
  process.stdout.write(JSON.stringify({ valid: verify(null, payload, publicKey, signature) }));
} catch (error) {
  process.stdout.write(JSON.stringify({ error: error?.name || "Error" }));
  process.exitCode = 2;
}
