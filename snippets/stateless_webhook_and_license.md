# Stateless Standard Webhooks & License Key Verification Reference Snippets

Copy-pasteable zero-dependency reference implementations for verifying **Polar.sh / Standard Webhooks (`HMAC-SHA256`)** and stateless license activations without storing customer secrets.

## 1. Cloudflare Workers / Web Crypto (Zero Dependencies)

```javascript
export async function verifyStandardWebhookWebCrypto(rawBody, secretWhsec, headers) {
  const msgId = headers.get("webhook-id") || "";
  const ts = headers.get("webhook-timestamp") || "";
  const sigHeader = headers.get("webhook-signature") || "";
  if (!msgId || !ts || !sigHeader) return false;

  // Replay guard (5 minutes)
  if (Math.abs(Math.floor(Date.now() / 1000) - Number(ts)) > 300) return false;

  const keyBytes = secretWhsec.startsWith("whsec_")
    ? Uint8Array.from(atob(secretWhsec.slice(6)), (c) => c.charCodeAt(0))
    : new TextEncoder().encode(secretWhsec);

  const cryptoKey = await crypto.subtle.importKey(
    "raw",
    keyBytes,
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const mac = await crypto.subtle.sign(
    "HMAC",
    cryptoKey,
    new TextEncoder().encode(`${msgId}.${ts}.${rawBody}`)
  );
  const expectedB64 = btoa(String.fromCharCode(...new Uint8Array(mac)));
  return sigHeader
    .split(/\s+/)
    .filter((s) => s.startsWith("v1,"))
    .some((s) => s.slice(3) === expectedB64);
}
```

## 2. Python 3 Standard Library (`hmac` + `hashlib`)

```python
from mor_toolkit import verify_standard_webhook

is_valid = verify_standard_webhook(
    payload_body=raw_body_str,
    secret="whsec_...",
    msg_id=request_headers["webhook-id"],
    timestamp=request_headers["webhook-timestamp"],
    signature_header=request_headers["webhook-signature"],
)
```
