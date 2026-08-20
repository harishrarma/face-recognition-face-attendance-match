"use client";

import { useEffect, useRef, useState } from "react";
import AdminShell from "@/components/AdminShell";
import { employeeService, recognitionService } from "@/services/api";
import Webcam from "react-webcam";

export default function Enrollment() {
  const cam = useRef<Webcam>(null);
  const [employees, setEmployees] = useState<any[]>([]);
  const [id, setId] = useState("");
  const [notice, setNotice] = useState("");
  const [replaceExisting, setReplaceExisting] = useState(false);
  const selectedEmployee = employees.find((employee) => String(employee.id) === id);
  const hasFace = Boolean(selectedEmployee?.face_count);

  const loadEmployees = () => {
    employeeService.list().then((response) => {
      setEmployees(response.data);
      if (!id && response.data[0]) setId(String(response.data[0].id));
    }).catch(() => setNotice("Unable to load employees."));
  };

  useEffect(() => { loadEmployees(); }, []);

  const enroll = async () => {
    const image = cam.current?.getScreenshot();
    if (!image || !id) { setNotice("Select an employee and allow camera access."); return; }
    if (hasFace && !replaceExisting) {
      setNotice("This employee already has one face ID. Enable Replace existing face ID to change it.");
      return;
    }
    try {
      const response = await recognitionService.enroll({ employee_id: Number(id), image_base64: image, replace_existing: replaceExisting });
      setNotice(`${response.data.message}${response.data.mock_mode ? " (development mock mode)" : ""}`);
      setReplaceExisting(false);
      loadEmployees();
    } catch (error: any) {
      setNotice(error?.response?.data?.detail || "Enrollment failed. Check the backend logs.");
    }
  };

  return <AdminShell title="Face enrollment" eyebrow="Recognition setup">
    <div className="grid gap-6 lg:grid-cols-[1.1fr_.9fr]">
      <div className="card overflow-hidden p-4">
        <div className="aspect-video overflow-hidden rounded-xl bg-slate-950"><Webcam ref={cam} screenshotFormat="image/jpeg" className="h-full w-full object-cover" videoConstraints={{ facingMode: "user" }} /></div>
        <button onClick={enroll} className="btn-primary mt-4 w-full">{hasFace && replaceExisting ? "Replace face ID" : "Capture & enroll face"}</button>
      </div>
      <div className="card p-6">
        <h2 className="font-semibold text-white">Choose employee</h2>
        <p className="mt-2 text-sm leading-6 text-slate-400">Each employee can have exactly one active face ID. Only an administrator can replace an existing ID.</p>
        <select className="input mt-6" value={id} onChange={(event) => { setId(event.target.value); setReplaceExisting(false); }}>
          <option value="">Select employee</option>
          {employees.map((employee) => <option key={employee.id} value={employee.id}>{employee.user?.full_name} · {employee.employee_id} · {employee.face_count ? "Face enrolled" : "No face"}</option>)}
        </select>
        {hasFace && <label className="mt-5 flex cursor-pointer items-center gap-3 text-sm text-slate-300"><input type="checkbox" checked={replaceExisting} onChange={(event) => setReplaceExisting(event.target.checked)} />Replace existing face ID</label>}
        {notice && <div className="mt-5 rounded-xl border border-blue-500/20 bg-blue-500/10 p-4 text-sm text-blue-300">{notice}</div>}
        <div className="mt-8 rounded-xl bg-slate-900 p-4 text-xs leading-5 text-slate-500">Use Face enrollment only for setup. Use the Attendance page to scan faces and mark employees present automatically.</div>
      </div>
    </div>
  </AdminShell>;
}
