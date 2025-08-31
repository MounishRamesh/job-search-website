import React, { useEffect, useState } from "react";
// Simple results page that calls /search
export default function Results({ setPage, datasetLoaded }: any) {
  const [skill, setSkill] = useState("");
  const [location, setLocation] = useState("");
  const [page, setP] = useState(1);
  const [perPage] = useState(20);
  const [items, setItems] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [message, setMessage] = useState("");

  useEffect(()=> { fetchResults(); }, [page]);

  async function fetchResults() {
    if(!datasetLoaded) {
      setMessage("No Database Found");
      setItems([]); setTotal(0); return;
    }
    const url = new URL("http://localhost:5000/search");
    if(skill) url.searchParams.set("skill", skill);
    if(location) url.searchParams.set("location", location);
    url.searchParams.set("page", String(page));
    url.searchParams.set("per_page", String(perPage));
    const res = await fetch(url.toString());
    const data = await res.json();
    if(res.ok) {
      setItems(data.items || []);
      setTotal(data.total || 0);
      setMessage("");
    } else {
      setMessage(data.error || "Error");
    }
  }

  function highlight(text: string, query: string) {
    if(!query) return text;
    const re = new RegExp('(' + query + ')', 'ig');
    return text.split(re).map((part, i)=> re.test(part) ? <mark key={i}>{part}</mark> : <span key={i}>{part}</span>);
  }

  return (
    <main>
      <div className="flex justify-between items-center mb-4">
        <div className="flex gap-2">
          <input placeholder="Skill (e.g. python)" value={skill} onChange={(e)=>setSkill(e.target.value)} className="px-2 py-1 border" />
          <input placeholder="Location" value={location} onChange={(e)=>setLocation(e.target.value)} className="px-2 py-1 border" />
          <button className="px-3 py-1 bg-[hsl(var(--primary))] text-white rounded" onClick={()=> { setP(1); fetchResults(); }}>Search</button>
        </div>
        <div>
          <button className="px-3 py-1 border rounded" onClick={()=> { setPage("home"); }}>Back to Home</button>
        </div>
      </div>

      {message && <div className="p-4 bg-yellow-100">{message}</div>}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {items.map(it=> (
          <div key={it._id} className="p-4 border rounded">
            <h4 className="font-semibold">{it.title} <span className="text-sm">at {it.company}</span></h4>
            <div className="text-sm">{it.location} • {it.experience} • {it.salary}</div>
            <div className="mt-2">Skills: {it.skills.join(", ")}</div>
            <p className="mt-2 text-sm">{highlight(it.description, skill)}</p>
          </div>
        ))}
      </div>

      <div className="mt-6 flex justify-between items-center">
        <div>Showing {items.length} of {total} results</div>
        <div className="flex gap-2 items-center">
          <button disabled={page<=1} onClick={()=> setP(page-1)} className="px-2 py-1 border rounded">Previous</button>
          <div>Page {page}</div>
          <button disabled={page*perPage>=total} onClick={()=> setP(page+1)} className="px-2 py-1 border rounded">Next</button>
        </div>
      </div>
    </main>
  );
}
