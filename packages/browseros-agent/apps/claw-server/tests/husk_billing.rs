//! Husk fork: a `--features husk` build has no billing gateway in any mode, so it never
//! contacts BrowserOS's billing service (Husk Cloud replaces it in a later plan).
#![cfg(feature = "husk")]

use claw_server::services::billing::BillingConfig;

#[test]
fn husk_build_has_no_billing_gateway() {
    assert!(BillingConfig::for_build(false).is_none(), "release mode");
    assert!(BillingConfig::for_build(true).is_none(), "dev mode");
}
