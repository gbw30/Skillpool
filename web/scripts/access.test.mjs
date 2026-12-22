// The site's only gate, and the address and device id the search limits count by. Run with `npm test`.
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { test } from "node:test";
import { accessToken, deviceId, deviceToken, secondsToMonday, siteGate, tokenFor } from "../lib/access.ts";
import { clientAddress } from "../lib/attempts.ts";

const DAY = 24 * 60 * 60 * 1000;

test("the access cookie is sealed with the code and lasts 30 days", () => {
  process.env.SITE_ACCESS_CODE = "test-code";
  assert.equal(siteGate(tokenFor("test-code")), "ok");
  assert.equal(tokenFor("wrong"), null);
  assert.equal(siteGate(accessToken("test-code", Date.now() - 29 * DAY)), "ok");
  assert.equal(siteGate(accessToken("test-code", Date.now() - 31 * DAY)), "locked");
  assert.equal(siteGate(accessToken("test-code", Date.now() + 10 * 60_000)), "locked"); // issued in the future
  assert.equal(siteGate(accessToken("another-code")), "locked");
  const [issued, mark] = accessToken("test-code").split(".");
  assert.equal(siteGate(`${Number(issued) - 1}.${mark}`), "locked"); // a changed time breaks the seal
  for (const junk of [undefined, "", "abc", ".", `${issued}.`, `.${mark}`]) assert.equal(siteGate(junk), "locked");
});

test("a visitor is counted by IPv4 address, or by IPv6 /64", () => {
  const from = (forwarded) => clientAddress({ headers: new Headers(forwarded ? { "x-forwarded-for": forwarded } : {}) });
  assert.equal(from("203.0.113.5, 10.0.0.1"), "203.0.113.5");
  assert.equal(from("::ffff:203.0.113.5"), "203.0.113.5");
  assert.equal(from("2001:db8:a:b:1:2:3:4"), "2001:db8:a:b::/64");
  assert.equal(from("2001:0DB8:000a:b::9"), "2001:db8:a:b::/64");
  assert.equal(from("2001:db8::1"), "2001:db8:0:0::/64");
  assert.notEqual(from("2001:db8:a:c::1"), from("2001:db8:a:b::1"));
  assert.equal(from(null), "unknown");
});

test("a device id counts only from a cookie this site sealed", () => {
  delete process.env.SERVICE_SIGNING_SECRET;
  assert.equal(deviceToken(), null); // nothing to seal it with
  assert.equal(deviceId("x."), null);
  process.env.SERVICE_SIGNING_SECRET = "test-secret";
  const token = deviceToken();
  const [id, mark] = token.split(".");
  assert.equal(deviceId(token), id);
  assert.notEqual(deviceToken(), token);
  // The access code is known to every visitor, so a seal made with it must not count.
  const byCode = createHmac("sha256", process.env.SITE_ACCESS_CODE ?? "test-code").update(`skillpool-device:${id}`).digest("hex");
  for (const forged of [undefined, "", ".", id, `${id}.`, `my-own-id.${mark}`, `${id}.${byCode}`]) assert.equal(deviceId(forged), null);
  process.env.SERVICE_SIGNING_SECRET = "another-secret";
  assert.equal(deviceId(token), null);
});

test("the device cookie lasts until Monday 00:00 UTC", () => {
  assert.equal(secondsToMonday(new Date("2026-12-28T00:00:00Z")), 7 * 24 * 60 * 60);
  assert.equal(secondsToMonday(new Date("2027-01-03T23:59:59Z")), 1);
  assert.equal(secondsToMonday(new Date("2026-12-23T12:00:00Z")), 4.5 * 24 * 60 * 60);
});
