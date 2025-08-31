import React, { useState } from "react";

export default function Home({ setDatasetLoaded }: { setDatasetLoaded: (s: string|null)=>void }) {
  const [message, setMessage] = useState("");

  async function uploadFile(e: React.FormEvent) {
    e.preventDefault();
    const inp = (document.getElementById("file") as HTMLInputElement);
    if(!inp.files || inp.files.length===0) { setMessage("No file selected"); return; }
    const f = inp.files[0];
    const fd = new FormData();
    fd.append("file", f);
    const res = await fetch("http://localhost:5000/upload", { method: "POST", body: fd });
    const data = await res.json();
    if(res.ok) {
      setMessage(data.message || "Uploaded");
      localStorage.setItem("dataset_loaded", data.message || "Dataset loaded");
      setDatasetLoaded(data.message || "Dataset loaded");
    } else {
      setMessage(data.error || JSON.stringify(data));
    }
  }

  return (
    <main>
      <section className="mb-6">
        <h2 className="text-xl font-semibold">About</h2>
        <p className="mt-2">A job analysis project on LinkedIn typically involves conducting a thorough examination of a specific job role listed on the LinkedIn platform. The aim of this project is to scrape LinkedIn jobs website, analyze it and build a web-page to show insights generated from it.</p>
      </section>

      <section className="mb-6">
        <h3 className="font-semibold">Tools & Technology</h3>
        <div className="flex gap-2 mt-2">
          {["Python","Flask","Pandas","TailwindCSS"].map(t=> (
            <span key={t} className="px-2 py-1 rounded bg-[hsl(var(--sidebar-accent))] text-[hsl(var(--sidebar-accent-foreground))]">{t}</span>
          ))}
        </div>
      </section>

      <section className="mb-6">
        <h3 className="font-semibold">Upload Dataset</h3>
        <form onSubmit={uploadFile} className="mt-2">
          <input id="file" type="file" accept=".csv,.xls,.xlsx,.json" />
          <button className="ml-2 px-3 py-1 bg-[hsl(var(--primary))] text-white rounded" type="submit">Upload</button>
        </form>
        <p className="mt-2 text-sm">{message}</p>
        <p className="mt-2 text-sm">Dataset loaded: <strong>{localStorage.getItem("dataset_loaded") || "No dataset loaded"}</strong></p>
      </section>
    </main>
  );
}
