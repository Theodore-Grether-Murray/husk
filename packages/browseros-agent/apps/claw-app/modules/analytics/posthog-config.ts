/** Public ingestion credentials embedded by the extension release pipeline. */
type AnalyticsEnv = {
  VITE_HUSK?: string
  VITE_CLAW_POSTHOG_KEY?: string
}

/**
 * The PostHog key for this build. Husk fork: a Husk build (VITE_HUSK=1) has none, so the
 * analytics wrapper never initialises and every capture is a no-op.
 */
export function posthogKeyFor(env: AnalyticsEnv): string | undefined {
  if (env.VITE_HUSK === '1') return undefined
  return env.VITE_CLAW_POSTHOG_KEY?.trim() || undefined
}

export const POSTHOG_KEY = posthogKeyFor(import.meta.env as AnalyticsEnv)

// Optional release secrets may be empty. Never resolve ingestion requests
// against the extension origin when no host was configured.
export const POSTHOG_HOST =
  (import.meta.env.VITE_CLAW_POSTHOG_HOST as string | undefined)?.trim() ||
  'https://us.i.posthog.com'
