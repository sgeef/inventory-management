import { ref, computed, onUnmounted } from "vue";
import { useLatestRequest } from "./useLatestRequest";

// Shared loading state for filtered views.
//
// - Out-of-order responses are discarded (latest request wins).
// - `initialLoading` is true only until the first successful load, so the
//   page keeps showing its content while later reloads run (`refreshing`).
//
// fetcher: () => Promise<result>; apply: (result) => void
export function useDataLoader(fetcher, apply) {
  const latest = useLatestRequest();
  const loading = ref(false);
  const error = ref(null);
  const hasLoaded = ref(false);

  const initialLoading = computed(() => loading.value && !hasLoaded.value);
  const refreshing = computed(() => loading.value && hasLoaded.value);

  const load = async () => {
    const token = latest.next();
    loading.value = true;
    error.value = null;
    try {
      const result = await fetcher();
      if (!latest.isLatest(token)) return;
      apply(result);
      hasLoaded.value = true;
    } catch (err) {
      if (!latest.isLatest(token)) return;
      console.error("Failed to load data:", err);
      error.value = true;
    } finally {
      if (latest.isLatest(token)) loading.value = false;
    }
  };

  onUnmounted(latest.cancel);

  return { load, loading, error, hasLoaded, initialLoading, refreshing };
}
