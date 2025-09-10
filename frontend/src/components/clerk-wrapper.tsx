import { env } from "@/env";
import { ClerkProvider } from "@clerk/clerk-react";

type ClerkWrapperProps = {
  children: React.ReactNode;
};

export function ClerkWrapper(props: ClerkWrapperProps) {
  const { children } = props;

  return (
    <ClerkProvider publishableKey={env.VITE_CLERK_PUBLISHABLE_KEY}>
      {children}
    </ClerkProvider>
  );
}
