import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useApiClient } from "@/lib/api-client";
import { createTrialBalanceTrialBalancesPost } from "@/api/generated/sdk.gen";
import type {
  CreateTrialBalanceRequest,
  TrialBalanceResponse,
} from "@/api/generated/types.gen";

interface CreateTrialBalanceParams {
  upload_token: string;
}

export function useCreateTrialBalance() {
  const client = useApiClient();
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      upload_token,
    }: CreateTrialBalanceParams): Promise<TrialBalanceResponse> => {
      const response = await createTrialBalanceTrialBalancesPost({
        client,
        body: {
          upload_token,
        },
      });

      if (response.error !== undefined) {
        throw new Error("Failed to create trial balance");
      }

      return response.data;
    },
    onSuccess: () => {
      // Invalidate trial balances query to refresh the list
      queryClient.invalidateQueries({ queryKey: ["trial-balances"] });
    },
    onError: (error) => {
      console.error("Failed to create trial balance:", error);
    },
  });
}