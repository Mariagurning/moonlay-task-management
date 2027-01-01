"use client";
import Chatbot from "./Chatbot";
import TaskActions from "./TaskActions";
import TaskForm from "./TaskForm";
import {useState,useEffect} from "react";
import {LogOut,CheckSquare} from "lucide-react";

type Task = {
 id:number;
 title:string;
 description:string;
 status:string;
 deadline:string;
 assignee:string;
 assignee_id:number;
};

export default function Dashboard({name}:{name:string}){
 const [tasks,setTasks]=useState<Task[]>([]);
 const [error,setError]=useState("");
 const [loading,setLoading]=useState(true);
 const [open,setOpen]=useState(false);
 const [editing,setEditing]=useState<Task|undefined>(undefined);
 const [refresh,setRefresh]=useState(0);
 const statuses=["Todo","In Progress","Done"];

 useEffect(()=>{
  const token=sessionStorage.getItem("token");
  fetch("/api/tasks",{
   headers:{Authorization:`Bearer ${token}`}
  })
  .then(async res=>{
   if(!res.ok) throw new Error();
   setTasks(await res.json());
  })
  .catch(()=>setError("Failed to load tasks. Please sign in again."))
  .finally(()=>setLoading(false));
 },[refresh]);

 function logout(){
  sessionStorage.removeItem("token");
  sessionStorage.removeItem("name");
  window.location.reload();
 }

 return (
 <main className="dashboard">
  <div className="workspace">
   <header>
    <strong><CheckSquare/> Taskora</strong>
    <button onClick={logout}>
     <LogOut size={18}/> Logout
    </button>
   </header>

   <h1>Hello, {name}! 👋</h1>
   <p>Small steps today, big achievements tomorrow.</p>

   {loading && <p>Loading tasks...</p>}
   {error && <p role="alert">{error}</p>}

   <div className="stats">
    {["Total Tasks",...statuses].map((s,i)=>(
     <div className="stat" key={s}>
      <span>{s}</span>
      <h2>{i===0 ? tasks.length :
       tasks.filter(t=>t.status===s).length}
      </h2>
     </div>
    ))}
   </div>

   <h2>My Workspace</h2>
   <button className="newtask" onClick={()=>{setEditing(undefined);setOpen(true)}}>+ New Task</button>
   <div className="board">
    {statuses.map(s=>(
     <div className="column" key={s}>
      <h3>{s}</h3>
      {tasks.filter(t=>t.status===s).map(t=>(
       <article key={t.id}>
        <h3>{t.title}</h3>
        <p>{t.description}</p>
        <small>📅 {t.deadline}</small>
        <p>👤 {t.assignee}</p>
        <TaskActions id={t.id} status={t.status} onEdit={()=>{setEditing(t);setOpen(true)}} onChanged={()=>setRefresh(v=>v+1)}/>
       </article>
      ))}
      {!loading && !error &&
       !tasks.some(t=>t.status===s) &&
       <p>No tasks yet</p>}
     </div>
    ))}
   </div>
  </div>
  {open && <TaskForm task={editing} onClose={()=>setOpen(false)} onSaved={()=>{setOpen(false);setRefresh(v=>v+1)}}/>}
   <Chatbot/>
 </main>
 );
}
