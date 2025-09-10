import { RouterProvider } from "@tanstack/react-router";

import { router } from "./router";
import { useClerkAuth } from "./hooks/use-clerk-auth";
import { ClerkWrapper } from "./components/clerk-wrapper";
import { QueryClientProvider, QueryClient } from "@tanstack/react-query";

function InnerApp() {
  const auth = useClerkAuth();

  if (auth.isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        Loading...
      </div>
    );
  }

  return <RouterProvider router={router} context={{ auth }} />;
}

const queryClient = new QueryClient();

export function App() {
  return (
    <ClerkWrapper>
      <QueryClientProvider client={queryClient}>
        <InnerApp />
      </QueryClientProvider>
    </ClerkWrapper>
  );
}
