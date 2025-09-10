import * as React from "react";
import { PlusIcon } from "lucide-react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import prettyBytes from "pretty-bytes";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Form, FormControl, FormItem, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { useCreateFileUpload } from "@/hooks/use-create-file-upload";
import { useUpdateFileUploadStatus } from "@/hooks/use-update-file-upload-status";
import { useCreateTrialBalance } from "@/hooks/use-create-trial-balance";

const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB
const ACCEPTED_FILE_TYPES = [
  "text/csv",
  "application/vnd.ms-excel",
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
];
const ACCEPTED_FILE_EXTENSIONS = [".csv", ".xlsx", ".xls"];

// Form schema only handles the trial balance creation with upload token
const trialBalanceSchema = z.object({
  upload_token: z.string(),
});

type TrialBalanceFormData = z.infer<typeof trialBalanceSchema>;

// File validation functions
const validateFile = (file: File): string | null => {
  if (file.size > MAX_FILE_SIZE) {
    return "File size must be less than 5MB";
  }

  const extension = "." + file.name.split(".").pop()?.toLowerCase();
  if (!ACCEPTED_FILE_EXTENSIONS.includes(extension)) {
    return "File must be CSV or Excel format (.csv, .xlsx, .xls)";
  }

  if (!ACCEPTED_FILE_TYPES.includes(file.type) && file.type !== "") {
    return "Invalid file type. Please select a CSV or Excel file";
  }

  return null;
};

interface UploadBalanceDialogProps {
  children?: React.ReactNode;
}

export function UploadBalanceDialog({ children }: UploadBalanceDialogProps) {
  const [open, setOpen] = React.useState(false);
  const [selectedFile, setSelectedFile] = React.useState<File | null>(null);
  const [fileError, setFileError] = React.useState<string | null>(null);
  const [uploadToken, setUploadToken] = React.useState<string | null>(null);
  const [isUploading, setIsUploading] = React.useState(false);
  const [uploadProgress, setUploadProgress] = React.useState(0);

  const createUploadMutation = useCreateFileUpload();
  const updateStatusMutation = useUpdateFileUploadStatus();
  const createTrialBalanceMutation = useCreateTrialBalance();

  const form = useForm<TrialBalanceFormData>({
    resolver: zodResolver(trialBalanceSchema),
    defaultValues: {
      upload_token: "",
    },
  });

  const handleOpenChange = (newOpen: boolean) => {
    if (!newOpen) {
      // Reset all state when dialog closes
      form.reset();
      setSelectedFile(null);
      setFileError(null);
      setUploadToken(null);
      setIsUploading(false);
      setUploadProgress(0);
      const fileInput = document.querySelector(
        'input[type="file"]',
      ) as HTMLInputElement;
      if (fileInput) {
        fileInput.value = "";
      }
    }
    setOpen(newOpen);
  };

  const onSubmit = async (data: TrialBalanceFormData) => {
    try {
      console.log("Creating trial balance with:", data);
      await createTrialBalanceMutation.mutateAsync({
        upload_token: data.upload_token,
      });

      // Close dialog on successful creation
      handleOpenChange(false);
    } catch (error) {
      console.error("Failed to create trial balance:", error);
      // Error handling - keep dialog open for retry
    }
  };

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] || null;
    setSelectedFile(file);
    setFileError(null);
    setUploadToken(null);

    if (file) {
      const error = validateFile(file);
      setFileError(error);
    }
  };

  const handleFileUpload = async () => {
    if (!selectedFile || fileError) return;

    setIsUploading(true);
    setUploadProgress(0);

    try {
      // Step 1: Get presigned upload URL
      const uploadResponse = await createUploadMutation.mutateAsync({
        original_filename: selectedFile.name,
        expected_content_type: selectedFile.type || "application/octet-stream",
      });

      // Step 2: Upload file to S3 using presigned URL
      setUploadProgress(25);

      const uploadToS3Response = await fetch(uploadResponse.upload_url, {
        method: "PUT",
        body: selectedFile,
        headers: {
          "Content-Type": selectedFile.type || "application/octet-stream",
        },
      });

      if (!uploadToS3Response.ok) {
        throw new Error("Failed to upload file to storage");
      }

      setUploadProgress(100);

      // Step 3: Update file status in backend
      await updateStatusMutation.mutateAsync({
        upload_token: uploadResponse.upload_token,
        actual_file_size: selectedFile.size,
        actual_content_type: selectedFile.type || "application/octet-stream",
      });

      // Step 4: Set upload token for trial balance creation
      setUploadToken(uploadResponse.upload_token);
      form.setValue("upload_token", uploadResponse.upload_token);
      form.trigger("upload_token");
    } catch (error) {
      console.error("File upload failed:", error);
      setFileError("Upload failed. Please try again.");
      setUploadToken(null);
    } finally {
      setIsUploading(false);
      setUploadProgress(0);
    }
  };

  const clearFile = () => {
    setSelectedFile(null);
    setFileError(null);
    setUploadToken(null);
    setUploadProgress(0);
    form.resetField("upload_token");
    const fileInput = document.querySelector(
      'input[type="file"]',
    ) as HTMLInputElement;
    if (fileInput) {
      fileInput.value = "";
    }
  };

  console.log({
    isUploading,
    uploadToken,
    isValid: form.formState.isValid,
  });
  console.log(form.getValues());

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogTrigger asChild>
        {children || (
          <Button variant="outline" size="sm">
            <PlusIcon />
            <span className="hidden lg:inline">Subir balanza</span>
          </Button>
        )}
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Subir nueva balanza</DialogTitle>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
            <div className="space-y-4">
              {/* File Selection Section */}
              <div>
                <label className="block text-sm font-medium mb-2">
                  Selecciona un documento
                </label>
                <Input
                  type="file"
                  accept=".csv,.xlsx,.xls"
                  onChange={handleFileChange}
                  className="cursor-pointer"
                  disabled={isUploading || !!uploadToken}
                />
                {fileError && (
                  <p className="text-destructive text-sm mt-1">{fileError}</p>
                )}
              </div>

              {/* File Info & Upload Section */}
              {selectedFile && (
                <div className="p-3 bg-muted rounded-md">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium">{selectedFile.name}</p>
                      <p className="text-xs text-muted-foreground">
                        {prettyBytes(selectedFile.size)}
                      </p>
                    </div>
                    {!uploadToken && (
                      <div className="flex gap-2">
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={clearFile}
                          disabled={isUploading}
                        >
                          Eliminar
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          onClick={handleFileUpload}
                          disabled={!!fileError || isUploading}
                        >
                          {isUploading ? "Subiendo..." : "Subir"}
                        </Button>
                      </div>
                    )}
                    {uploadToken && (
                      <div className="text-green-600 text-sm font-medium">
                        ✓ Subido
                      </div>
                    )}
                  </div>

                  {/* Upload Progress */}
                  {isUploading && (
                    <div className="mt-2">
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${uploadProgress}%` }}
                        ></div>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">
                        {uploadProgress}%
                      </p>
                    </div>
                  )}
                </div>
              )}
            </div>

            <div className="flex justify-end space-x-2 pt-4">
              <Button
                type="button"
                variant="outline"
                onClick={() => setOpen(false)}
                disabled={isUploading || createTrialBalanceMutation.isPending}
              >
                Cancelar
              </Button>
              <Button
                type="submit"
                disabled={
                  !uploadToken ||
                  isUploading ||
                  !form.formState.isValid ||
                  createTrialBalanceMutation.isPending
                }
              >
                {createTrialBalanceMutation.isPending
                  ? "Creando..."
                  : "Crear nueva balanza"}
              </Button>
            </div>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
