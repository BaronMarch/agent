import '@testing-library/jest-dom'
import { afterEach, vi } from 'vitest'
import { cleanup } from '@testing-library/vue'

// Silence Dart Sass legacy JS API deprecation in Vitest workers
process.env.SASS_SILENCE_DEPRECATIONS = 'legacy-js-api'

afterEach(() => {
  cleanup()
  localStorage.clear()
  vi.clearAllMocks()
})
