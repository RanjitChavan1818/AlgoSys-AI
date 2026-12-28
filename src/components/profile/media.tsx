import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { profileApi } from "@/services/api";
import type { Kind } from "@/types/profile";
export function useUrl(blob?: Blob) {
  const [url, set] = useState<string>();
  useEffect(() => {
    if (!blob) {
      set(undefined);
      return;
    }
    const src = URL.createObjectURL(blob);
    set(src);
    return () => URL.revokeObjectURL(src);
  }, [blob]);
  return blob ? url : undefined;
}
export function usePhoto(kind: Kind, version?: string, original = false) {
  const query = useQuery({
    queryKey: ["profile-image", kind, version, original],
    enabled: !!version,
    queryFn: () => profileApi.photo(kind, original),
    gcTime: 0,
    staleTime: Infinity,
    retry: false,
  });
  return useUrl(query.data);
}
