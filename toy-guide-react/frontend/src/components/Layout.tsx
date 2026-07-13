import { Outlet } from "react-router-dom";

import SideNav from "@/components/SideNav";

export default function Layout() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 via-slate-50 to-blue-50">
      <SideNav />

      <main className="min-h-screen min-w-0 lg:ml-[300px]">
        <Outlet />
      </main>
    </div>
  );
}
