import { createFileRoute, Outlet, redirect } from "@tanstack/react-router";
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar";
import { AppSidebar } from "@/components/layout/AppSidebar";
import { authApi } from "@/services/api";
import { Topbar } from "@/components/layout/Topbar";

export const Route = createFileRoute("/_shell")({
  ssr: false,
  beforeLoad: async () => {
    const user = await authApi.currentUser().catch(() => null);
    if (!user) throw redirect({ to: "/login" });
  },
  component: Shell,
});

function Shell() {
  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset className="min-w-0 bg-transparent">
        <Topbar />
        <main className="mx-auto w-full max-w-[1400px] flex-1 p-3 md:p-6">
          <Outlet />
        </main>
      </SidebarInset>
    </SidebarProvider>
  );
}
