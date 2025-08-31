import React, { useEffect, useState } from "react";
import Home from "./Home";
import Results from "./Results";

export const App: React.FC = () => {
  const [page, setPage] = useState<"home"|"results">("home");
  const [datasetLoaded, setDatasetLoaded] = useState<string | null>(localStorage.getItem("dataset_loaded"));

  useEffect(()=> {
    // persist dataset badge even after navigation (localStorage)
    const onStorage = () => setDatasetLoaded(localStorage.getItem("dataset_loaded"));
    window.addEventListener("storage", onStorage);
    return ()=> window.removeEventListener("storage", onStorage);
  },[]);

  return (
    <div className="min-h-screen bg-[hsl(var(--background))] text-[hsl(var(--foreground))] p-6">
      <header className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Job Search Analysis</h1>
        <div>
          <button className="mr-2 px-3 py-1 bg-[hsl(var(--primary))] text-white rounded" onClick={()=> setPage("home")}>Home</button>
          <button className="px-3 py-1 border rounded" onClick={()=> setPage("results")}>Results</button>
        </div>
      </header>

      {page==="home" ? <Home setDatasetLoaded={setDatasetLoaded} /> : <Results setPage={setPage} datasetLoaded={datasetLoaded} />}
    </div>
  );
};
