import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useApiClient } from "@/lib/api-client";
import { createUploadUrlFilesUploadUrlPost } from "@/api/generated/sdk.gen";
import type {
  FileUploadRequest,
  FileUploadResponse,
} from "@/api/generated/types.gen";

export function useCreateFileUpload() {
  const client = useApiClient();
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: FileUploadRequest,
    ): Promise<FileUploadResponse> => {
      const response = await createUploadUrlFilesUploadUrlPost({
        client,
        body: data,
      });

      if (response.error !== undefined) {
        throw new Error("Failed to create upload URL");
      }

      return response.data;
    },
    onSuccess: () => {
      // Invalidate trial balances query since a new upload might affect the list
      queryClient.invalidateQueries({ queryKey: ["trial-balances"] });
    },
    onError: (error) => {
      console.error("Failed to create upload URL:", error);
    },
  });
}
