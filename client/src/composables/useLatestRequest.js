// Guards against stale responses: only the most recently started request
// is allowed to apply its result.
//
//   const latest = useLatestRequest()
//   const token = latest.next()
//   const data = await fetchSomething()
//   if (!latest.isLatest(token)) return   // a newer request has started
export function useLatestRequest() {
  let current = 0;

  const next = () => ++current;
  const isLatest = (token) => token === current;
  // Invalidate any in-flight request (e.g. on unmount)
  const cancel = () => {
    current++;
  };

  return { next, isLatest, cancel };
}
