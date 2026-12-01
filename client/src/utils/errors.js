// Turn an axios/FastAPI error into a displayable string.
// Handles string `detail`, array `detail` (FastAPI 422: join `msg` fields) and network errors.
export function extractError(err, fallback = 'Request failed', networkFallback = fallback) {
  const detail = err?.response?.data?.detail
  if (typeof detail === 'string' && detail) return detail
  if (Array.isArray(detail)) {
    const joined = detail
      .map((d) => (typeof d === 'string' ? d : d?.msg))
      .filter(Boolean)
      .join('; ')
    if (joined) return joined
  }
  if (err && !err.response) return networkFallback
  return fallback
}
