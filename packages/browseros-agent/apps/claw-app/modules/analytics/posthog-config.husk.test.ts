import { describe, expect, it } from 'bun:test'
import { posthogKeyFor } from './posthog-config'

// Husk fork: a Husk build (VITE_HUSK=1) never sends analytics, even when the release
// pipeline supplies a PostHog key; every capture path no-ops without a key.
describe('Husk analytics', () => {
  it('has no PostHog key in Husk builds', () => {
    expect(
      posthogKeyFor({ VITE_HUSK: '1', VITE_CLAW_POSTHOG_KEY: 'phc_x' }),
    ).toBeUndefined()
  })

  it('keeps the configured key in other builds', () => {
    expect(posthogKeyFor({ VITE_CLAW_POSTHOG_KEY: ' phc_x ' })).toBe('phc_x')
    expect(posthogKeyFor({})).toBeUndefined()
  })
})
