import { useQuery } from "@tanstack/react-query";
import { useApiClient } from "@/lib/api-client";
import { getTrialBalancesTrialBalancesGet } from "@/api/generated/sdk.gen";
import type { TrialBalanceResponse } from "@/api/generated/types.gen";

export function useGetTrialBalances() {
  const client = useApiClient();

  return useQuery({
    queryKey: ["trial-balances"],
    queryFn: async () => {
      const response = await getTrialBalancesTrialBalancesGet({ client });

      if (response.error !== undefined) {
        throw new Error("Failed to fetch trial balances");
      }

      return response.data ?? ([] as TrialBalanceResponse[]);
    },
  });
}
