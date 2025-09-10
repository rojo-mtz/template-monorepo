import { createFileRoute, redirect } from "@tanstack/react-router";
import { SignUp } from "@clerk/clerk-react";

export const Route = createFileRoute("/signup")({
  beforeLoad: ({ context, search }) => {
    if (context.auth.isAuthenticated) {
      const redirectTo =
        (search as { redirect_url?: string })?.redirect_url || "/";

      throw redirect({
        to: redirectTo,
      });
    }
  },
  component: SignUpPage,
});

function SignUpPage() {
  const search = Route.useSearch() as { redirect_url?: string };
  const redirectUrl = search?.redirect_url || "/";

  return (
    <div className="grid min-h-svh lg:grid-cols-2">
      <div className="flex flex-col gap-4 p-6 md:p-10">
        <div className="flex flex-1 items-center justify-center">
          <div className="w-full max-w-xs">
            <SignUp signInUrl="/login" fallbackRedirectUrl={redirectUrl} />
          </div>
        </div>
      </div>
      <div className="bg-muted relative hidden lg:flex items-center justify-center">
        <img
          src="/login_hero_img.png"
          alt="Monthly financial dashboard preview"
          className="max-w-2xl max-h-full object-cover"
        />
      </div>
    </div>
  );
}
