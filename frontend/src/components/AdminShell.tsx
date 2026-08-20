"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { LayoutDashboard, Users, ClipboardCheck, ScanFace, LogOut, ShieldCheck } from "lucide-react";

const nav = [
  ["Dashboard", "/dashboard", LayoutDashboard],
  ["Employees", "/employees", Users],
  ["Attendance", "/attendance", ClipboardCheck],
  ["Face enrollment", "/enrollment", ScanFace],
] as const;

export default function AdminShell({ title, eyebrow, children }: { title: string; eyebrow?: string; children: React.ReactNode }) {
  const pathname = usePathname(); const router = useRouter();
  return <div className="min-h-screen bg-[#0f172a]">
    <aside className="fixed inset-y-0 left-0 z-20 hidden w-64 border-r border-slate-800 bg-[#111c31] px-5 py-6 lg:block">
      <div className="mb-10 flex items-center gap-3"><div className="rounded-xl bg-blue-500/15 p-2 text-blue-400"><ShieldCheck size={22}/></div><div><p className="font-bold tracking-tight text-white">AttendAI</p><p className="text-xs text-slate-500">Admin console</p></div></div>
      <nav className="space-y-2">{nav.map(([label, href, Icon]) => <Link key={href} href={href} className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm transition ${pathname === href ? "bg-blue-500 text-white shadow-lg shadow-blue-950/30" : "text-slate-400 hover:bg-slate-800 hover:text-white"}`}><Icon size={18}/>{label}</Link>)}</nav>
      <button onClick={() => { localStorage.removeItem("token"); router.push("/login"); }} className="absolute bottom-6 flex items-center gap-3 px-3 py-3 text-sm text-slate-500 hover:text-white"><LogOut size={18}/>Sign out</button>
    </aside>
    <main className="lg:pl-64"><header className="border-b border-slate-800 bg-[#0f172a]/80 px-6 py-6 backdrop-blur lg:px-10"><p className="text-xs font-semibold uppercase tracking-[.2em] text-blue-400">{eyebrow || "Operations"}</p><h1 className="mt-1 text-2xl font-bold text-white">{title}</h1></header><div className="p-6 lg:p-10">{children}</div></main>
  </div>;
}
