"use client";
import {useWorkspace,workspaceHeaders} from "./WorkspaceContext";
import {useState} from "react";
import {Pencil,Trash2} from "lucide-react";

type Props={
 id:number;
 status:string;
 onEdit:()=>void;
 onChanged:()=>void;
};

export default function TaskActions({
 id,status,onEdit,onChanged
}:Props){
 const {active}=useWorkspace();
 const [busy,setBusy]=useState(false);
 const [error,setError]=useState("");

 async function request(method:string,value?:string){
  if(method==="DELETE" &&
   !window.confirm("Delete this task permanently?")) return;

  setBusy(true);
  setError("");
  try{
   const url="/api/tasks/"+id+
    (method==="PATCH"?"/status":"");

   const res=await fetch(url,{
    method,
    headers:{
     "Content-Type":"application/json",
     ...workspaceHeaders(active),Authorization:"Bearer "+sessionStorage.getItem("token")
    },
    body:value?JSON.stringify({status:value}):undefined
   });

   if(!res.ok) throw new Error();
   onChanged();
  }catch{
   setError("Unable to update task. Please try again.");
  }finally{
   setBusy(false);
  }
 }

 return (
  <div>
   <select className="statusSelect"
    aria-label="Change task status"
    value={status}
    disabled={busy}
    onChange={e=>request("PATCH",e.target.value)}>
    <option>Todo</option>
    <option>In Progress</option>
    <option>Done</option>
   </select>

   <div className="taskActions">
    <button disabled={busy} onClick={onEdit}>
     <Pencil size={15}/> Edit
    </button>
    <button disabled={busy}
     onClick={()=>request("DELETE")}>
     <Trash2 size={15}/> Delete
    </button>
   </div>
   {error&&<p role="alert">{error}</p>}
  </div>
 );
}
