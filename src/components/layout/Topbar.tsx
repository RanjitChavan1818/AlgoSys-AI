import {usePhoto} from "@/components/profile/media";
import { Link, useNavigate } from "@tanstack/react-router";
import { Bell, Flame, LogOut, Search, Settings, User, Zap } from "lucide-react";
import { SidebarTrigger } from "@/components/ui/sidebar";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { Input } from "@/components/ui/input";
import { useQueryClient, useSuspenseQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { authApi, userApi, dashboardApi } from "@/services/api";

export function Topbar() {
  const navigate = useNavigate();
  const qc = useQueryClient();
  const { data: user } = useSuspenseQuery({ queryKey: ["me"], queryFn: userApi.me });
 const photo=usePhoto("avatar",user.avatar);
  const { data: dashboard } = useSuspenseQuery({
    queryKey: ["dashboard"],
    queryFn: dashboardApi.get,
  });
  return (
    <header className="glass sticky top-0 z-20 flex h-14 items-center gap-3 border-x-0 border-t-0 px-3 md:px-5">
      <SidebarTrigger />
      <div className="relative hidden max-w-sm flex-1 md:block">
        <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search topics, problems…"
          className="h-9 border-border bg-muted/50 pl-9"
        />
      </div>
      <div className="ml-auto flex items-center gap-2">
        <div className="hidden items-center gap-1 rounded-full bg-muted/60 px-3 py-1 text-xs font-medium sm:flex">
          <Flame className="size-3.5 text-gold" /> {dashboard.streak}
        </div>
        <div className="hidden items-center gap-1 rounded-full bg-muted/60 px-3 py-1 text-xs font-medium sm:flex">
          <Zap className="size-3.5 text-cyan" /> {user.xp.toLocaleString()} XP
        </div>
        <Popover>
          <PopoverTrigger asChild>
            <Button variant="ghost" size="icon" aria-label="Notifications">
              <Bell className="size-4" />
            </Button>
          </PopoverTrigger>
          <PopoverContent align="end" className="w-80 p-0">
            <div className="border-b px-4 py-3 text-sm font-semibold">Notifications</div>
            <ul className="divide-y divide-border">
              <li className="px-4 py-3 text-sm text-muted-foreground">No notifications.</li>
            </ul>
          </PopoverContent>
        </Popover>
        <DropdownMenu>
          <DropdownMenuTrigger
            aria-label="Account menu"
            className="rounded-full ring-2 ring-primary/50"
          >
            <Avatar className="size-8">
              <AvatarImage src={photo||user.avatarUrl||undefined} />
              <AvatarFallback>{user.name.slice(0, 1)}</AvatarFallback>
            </Avatar>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56">
            <DropdownMenuLabel>
              <div>{user.name}</div>
              <div className="text-xs font-normal text-muted-foreground">
                Level {user.level} · {user.title}
              </div>
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem asChild>
              <Link to="/profile">
                <User /> Profile
              </Link>
            </DropdownMenuItem>
            <DropdownMenuItem asChild>
              <Link to="/profile">
                <Settings /> Settings
              </Link>
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem
              onClick={async () => {
                await authApi.logout();
                qc.clear();
                await navigate({ to: "/login" });
              }}
            >
              <LogOut /> Log out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
