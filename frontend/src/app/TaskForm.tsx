"use client";
import {useWorkspace,workspaceHeaders} from "./WorkspaceContext";
import {useState,useEffect} from "react";

type User={id:number;name:string};

export default function TaskForm(
 {onClose,onSaved,task}:{
 onClose:()=>void;
 task?:{id:number;title:string;description:string;status:string;deadline:string;deadline_time?:string|null;assignee_id:number};
 onSaved:()=>void;
 }
){
 const {active}=useWorkspace();
 const [users,setUsers]=useState<User[]>([]);
 const [error,setError]=useState("");
 const [saving,setSaving]=useState(false);

 useEffect(()=>{
  fetch("/api/users",{
   headers:{
    ...workspaceHeaders(active),Authorization:"Bearer "+sessionStorage.getItem("token")
   }
  }).then(async r=>{
   if(!r.ok) throw new Error();
   setUsers(await r.json());
  }).catch(()=>setError("Unable to load users"));
 },[]);

 async function save(e:React.FormEvent<HTMLFormElement>){
  e.preventDefault();
  const form=new FormData(e.currentTarget);
  const data={
   ...Object.fromEntries(form),
   deadline_time:form.get("deadline_time") || null,
   assignee_id:Number(form.get("assignee_id"))
  };
  setSaving(true);
  setError("");
  try{
   const res=await fetch(task?"/api/tasks/"+task.id:"/api/tasks",{
    method:task?"PUT":"POST",
    headers:{
     "Content-Type":"application/json",
     ...workspaceHeaders(active),Authorization:"Bearer "+sessionStorage.getItem("token")
    },
    body:JSON.stringify(data)
   });
   if(!res.ok) throw new Error();
   onSaved();
  }catch{
   setError("Unable to save task. Check your input.");
  }finally{
   setSaving(false);
  }
 }

 return (
 <div className="overlay">
  <form className="taskform" onSubmit={save}>
   <h2>{task?"✏️ Edit Task":"✨ New Task"}</h2>
   <label>Task Title
    <input name="title" defaultValue={task?.title} required maxLength={200}
     placeholder="What needs to be done?"/>
   </label>
   <label>Description
    <textarea name="description" defaultValue={task?.description} required
     placeholder="Write task details..."/>
   </label>
   <label>Status
    <select name="status" defaultValue={task?.status}>
     <option>Todo</option>
     <option>In Progress</option>
     <option>Done</option>
    </select>
   </label>
   <label>Deadline
    <input type="date" name="deadline" defaultValue={task?.deadline} required/>
   </label>
   <label>Deadline Time (WIB)
    <input type="time" name="deadline_time" defaultValue={task?.deadline_time?.slice(0,5) || ""}/>
   </label>
   <label>Assignee
    <select name="assignee_id" key={users.length} defaultValue={task?.assignee_id} required>
     <option value="">Select assignee</option>
     {users.map(u=>(
      <option key={u.id} value={u.id}>{u.name}</option>
     ))}
    </select>
   </label>
   {error&&<p role="alert">{error}</p>}
   <button disabled={saving||!users.length}>
    {saving?"Saving...":task?"Save Changes":"Create Task"}
   </button>
   <button type="button" className="cancel"
    onClick={onClose} disabled={saving}>Cancel</button>
  </form>
 </div>
 );
}
