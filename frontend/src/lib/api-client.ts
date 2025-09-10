import { useAuth } from "@clerk/clerk-react";
import { client } from "@/api/generated/client.gen";
import { env } from "@/env";

// Initialize the API client with base configuration
client.setConfig({
  baseUrl: env.VITE_API_BASE_URL,
});

// Custom hook to set up authenticated API client
export function useApiClient() {
  const { getToken } = useAuth();

  // Set up request interceptor for authentication
  client.interceptors.request.use(async (request) => {
    try {
      // Get the token from Clerk
      const token = await getToken();

      if (token) {
        // Add Authorization header
        request.headers.set("Authorization", `Bearer ${token}`);
      }

      return request;
    } catch (error) {
      console.error("Failed to get authentication token:", error);
      return request;
    }
  });

  // Set up response interceptor for error handling
  // client.interceptors.response.use(
  //   (response) => response,
  //   async (error) => {
  //     // Handle 401 errors by potentially refreshing token
  //     if (error?.status === 401) {
  //       console.error("Authentication failed - token may be expired");
  //       // Could trigger a sign-in redirect here if needed
  //     }

  //     return Promise.reject(error);
  //   },
  // );

  return client;
}

// Export the configured client for direct use if needed
export { client };
