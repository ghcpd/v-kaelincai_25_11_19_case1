# Test Case Descriptions

Each case lives in `test_data_orders.json` and is used by both projects.

| ID   | Classification                   | Scenario / Targeted Rules |
|------|----------------------------------|---------------------------|
| TC1  | normal                           | Valid multi-item order with `WELCOME10` coupon; verifies pricing/discount/shipping invariants. |
| TC2  | boundary                         | Minimal valid order (single item, no coupon); shipping fee applies. |
| TC3  | boundary                         | Large order with `HIGH50` percent coupon capped; exercises cap logic and shipping waiver. |
| TC4  | invalid, inventory               | Insufficient inventory; expects `INSUFFICIENT_INVENTORY`. |
| TC5  | invalid, hidden-vulnerability    | Client price lower than authoritative; expects `PRICE_MISMATCH`. |
| TC6  | invalid, coupon                  | Expired coupon; expects `INVALID_COUPON`. |
| TC7  | invalid, non-string-input        | Numeric `coupon_code`; expects `INVALID_FIELD_TYPE`. |
| TC8  | invalid, missing-fields          | Missing `user_id`; expects `MISSING_FIELD`. |
| TC9  | invalid, malformed               | `items` provided as string; expects `INVALID_FIELD_TYPE`. |
| TC10 | normal, idempotency              | Repeat order with `idempotency_key`; second call returns same order ID without double reservation. |
| TC11 | complex-nested                   | Deep metadata with unexpected keys; should still succeed. |
| TC12 | invalid, boundary                | Zero quantity; expects `INVALID_QUANTITY`. |
