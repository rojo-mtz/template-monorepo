import { useMutation } from "@tanstack/react-query";
import { useApiClient } from "@/lib/api-client";
import { updateFileUploadStatusFilesUploadTokenStatusPatch } from "@/api/generated/sdk.gen";
import type {
  UpdateFileUploadStatusRequest,
  FileUploadStatusResponse,
} from "@/api/generated/types.gen";

interface UpdateFileUploadStatusParams {
  upload_token: string;
  actual_file_size: number;
  actual_content_type: string;
}

export function useUpdateFileUploadStatus() {
  const client = useApiClient();

  return useMutation({
    mutationFn: async ({
      upload_token,
      actual_file_size,
      actual_content_type,
    }: UpdateFileUploadStatusParams): Promise<FileUploadStatusResponse> => {
      const response = await updateFileUploadStatusFilesUploadTokenStatusPatch({
        client,
        path: {
          upload_token,
        },
        body: {
          actual_file_size,
          actual_content_type,
        },
      });

      if (response.error !== undefined) {
        throw new Error("Failed to update file upload status");
      }

      return response.data;
    },
    onError: (error) => {
      console.error("Failed to update file upload status:", error);
    },
  });
}