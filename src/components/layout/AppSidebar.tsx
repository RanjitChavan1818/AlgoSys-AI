import { Link, useRouterState } from "@tanstack/react-router";
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar";
import { navItems } from "@/lib/nav";
import { Logo } from "./Logo";
import { useSuspenseQuery } from "@tanstack/react-query";
import { userApi } from "@/services/api";
import { levelProgress } from "@/lib/level";

export function AppSidebar() {
  const path = useRouterState({ select: (s) => s.location.pathname });
  const { state, setOpenMobile } = useSidebar();
  const collapsed = state === "collapsed";
  const { data: user } = useSuspenseQuery({ queryKey: ["me"], queryFn: userApi.me });
  const { pct } = levelProgress(user);
  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="h-14 justify-center px-3">
        <Logo compact={collapsed} />
      </SidebarHeader>
      <SidebarContent>
        <SidebarGroup>
          <SidebarMenu>
            {navItems.map((item) => {
              const active = item.to === "/" ? path === "/" : path.startsWith(item.to);
              return (
                <SidebarMenuItem key={item.to}>
                  <SidebarMenuButton
                    asChild
                    isActive={active}
                    tooltip={item.label}
                    className="data-[active=true]:bg-sidebar-accent data-[active=true]:text-sidebar-accent-foreground data-[active=true]:shadow-[inset_2px_0_0_var(--primary)]"
                  >
                    <Link to={item.to} onClick={() => setOpenMobile(false)}>
                      <item.icon className={active ? "text-primary" : ""} />
                      <span>{item.label}</span>
                    </Link>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              );
            })}
          </SidebarMenu>
        </SidebarGroup>
      </SidebarContent>
      {!collapsed && (
        <SidebarFooter className="p-3">
          <div className="panel p-3">
            <div className="flex justify-between text-xs">
              <span className="text-muted-foreground">Level {user.level}</span>
              <span className="font-mono text-cyan">{user.xpForNextLevel>0?pct+"%":user.xp+" XP"}</span>
            </div>
            {user.xpForNextLevel>0 && <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-muted">
              <div className="h-full rounded-full bg-gradient-xp" style={{ width: `${pct}%` }} />
            </div>}
          </div>
        </SidebarFooter>
      )}
    </Sidebar>
  );
}
