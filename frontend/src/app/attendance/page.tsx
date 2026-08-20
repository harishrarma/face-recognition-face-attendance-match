"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import AdminShell from "@/components/AdminShell";
import { attendanceService, recognitionService } from "@/services/api";
import Webcam from "react-webcam";

export default function Attendance() {
  const cam = useRef<Webcam>(null);
  const scanning = useRef(false);
  const [rows, setRows] = useState<any[]>([]);
  const [isScanning, setIsScanning] = useState(true);
  const [scanMessage, setScanMessage] = useState("Camera is starting. Look at the camera to check in.");
  const [lastMatch, setLastMatch] = useState<any>(null);

  const loadRows = useCallback(() => {
    attendanceService.list().then((response) => setRows(response.data)).catch(() => setScanMessage("Could not load attendance records."));
  }, []);

  useEffect(() => { loadRows(); }, [loadRows]);

  useEffect(() => {
    if (!isScanning) return;
    const timer = window.setInterval(async () => {
      if (scanning.current) return;
      const image = cam.current?.getScreenshot();
      if (!image) return;
      scanning.current = true;
      try {
        const response = await recognitionService.recognize({ image_base64: image, device_id: "attendance-webcam" });
        const result = response.data;
        setLastMatch(result);
        setScanMessage(result.is_known ? `${result.name}: ${result.message}` : "No enrolled face detected. Keep looking at the camera.");
        if (result.attendance_marked || result.message === "Already checked in") loadRows();
      } catch (error: any) {
        setScanMessage(error?.response?.data?.detail || "Recognition failed. Check the backend connection.");
      } finally {
        scanning.current = false;
      }
    }, 2200);
    return () => window.clearInterval(timer);
  }, [isScanning, loadRows]);

  return <AdminShell title="Attendance scanner" eyebrow="Live time & presence">
    <div className="grid gap-6 xl:grid-cols-[1.05fr_.95fr]">
      <div className="card overflow-hidden p-4">
        <div className="relative aspect-video overflow-hidden rounded-xl bg-slate-950"><Webcam ref={cam} audio={false} screenshotFormat="image/jpeg" className="h-full w-full object-cover" videoConstraints={{ facingMode: "user" }} /><div className={`absolute left-4 top-4 rounded-full px-3 py-1 text-xs font-semibold ${isScanning ? "bg-emerald-500 text-slate-950" : "bg-slate-700 text-slate-200"}`}>{isScanning ? "SCANNING" : "PAUSED"}</div></div>
        <div className="mt-4 flex items-center justify-between gap-4"><p className="text-sm text-slate-300">{scanMessage}</p><button onClick={() => setIsScanning((value) => !value)} className="btn-primary shrink-0">{isScanning ? "Pause scanner" : "Start scanner"}</button></div>
        {lastMatch?.is_known && <div className="mt-4 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4"><p className="text-sm font-semibold text-emerald-300">{lastMatch.name}</p><p className="mt-1 text-xs text-emerald-200/80">{lastMatch.attendance_marked ? "Present marked automatically" : lastMatch.message} · Confidence {(lastMatch.confidence * 100).toFixed(0)}%</p></div>}
      </div>
      <div className="card overflow-hidden"><div className="flex items-center justify-between border-b border-slate-700 p-6"><div><h2 className="font-semibold text-white">Today&apos;s presence</h2><p className="mt-1 text-sm text-slate-400">Recognized employees appear here automatically.</p></div><span className="rounded-full bg-blue-500/10 px-3 py-1 text-xs text-blue-400">{rows.length} present</span></div><div className="max-h-[460px] overflow-y-auto">{rows.map((row) => <div key={row.id} className="flex items-center justify-between border-b border-slate-700/60 px-6 py-4"><div><p className="font-medium text-white">{row.employee_name || "Unknown"}</p><p className="text-xs text-slate-500">{row.employee_code} · {row.check_in ? new Date(row.check_in).toLocaleTimeString() : "—"}</p></div><span className="rounded-full bg-emerald-500/10 px-2.5 py-1 text-xs font-semibold text-emerald-400">PRESENT</span></div>)}{!rows.length && <p className="px-6 py-12 text-center text-sm text-slate-500">No one has checked in today.</p>}</div></div>
    </div>
    <div className="card mt-6 overflow-hidden"><div className="border-b border-slate-700 p-6"><h2 className="font-semibold text-white">Attendance history</h2></div><div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="bg-slate-900/50 text-xs uppercase text-slate-500"><tr><th className="px-6 py-4">Employee</th><th className="px-6 py-4">Date</th><th className="px-6 py-4">Check in</th><th className="px-6 py-4">Status</th><th className="px-6 py-4">Confidence</th></tr></thead><tbody>{rows.map((row) => <tr key={`history-${row.id}`} className="border-t border-slate-700/60"><td className="px-6 py-4 font-medium text-white">{row.employee_name || "Unknown"}</td><td className="px-6 py-4 text-slate-400">{row.date ? new Date(row.date).toLocaleDateString() : "—"}</td><td className="px-6 py-4 text-slate-300">{row.check_in ? new Date(row.check_in).toLocaleTimeString() : "—"}</td><td className="px-6 py-4 text-emerald-400">{String(row.status).toLowerCase()}</td><td className="px-6 py-4 text-slate-400">{row.confidence ? `${(row.confidence * 100).toFixed(0)}%` : "—"}</td></tr>)}</tbody></table></div></div>
  </AdminShell>;
}
