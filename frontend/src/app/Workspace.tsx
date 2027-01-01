"use client";
import {useState,useEffect} from "react";

type Team={
 id:number;
 name:string;
 type:string;
 role:string;
};

type Invite={
 id:number;
 team:string;
 invited_by:string;
};

export default function Workspace({
 active,onChange
}:{
 active:number;
 onChange:(id:number)=>void;
}){
 const [teams,setTeams]=useState<Team[]>([]);
 const [invites,setInvites]=useState<Invite[]>([]);
 const [show,setShow]=useState(false);
 const [notice,setNotice]=useState("");
 const [refresh,setRefresh]=useState(0);

 useEffect(()=>{
  const headers={
   Authorization:"Bearer "+sessionStorage.getItem("token")
  };

  async function load(){
   try{
    const a=await fetch("/api/workspaces",{headers});
    const b=await fetch("/api/invitations",{headers});
    if(!a.ok||!b.ok)throw new Error();
    setTeams(await a.json());
    setInvites(await b.json());
   }catch{
    setNotice("Unable to load workspaces");
   }
  }

  load();
  const timer=setInterval(load,20000);
  return ()=>clearInterval(timer);
 },[refresh]);

 async function send(url:string,data:object){
  try{
   const res=await fetch("/api/"+url,{
    method:"POST",
    headers:{
     "Content-Type":"application/json",
     Authorization:"Bearer "+sessionStorage.getItem("token")
    },
    body:JSON.stringify(data)
   });
   const result=await res.json();

   if(!res.ok){
    setNotice(typeof result.detail==="string"
     ?result.detail:"Invalid input");
    return;
   }

   setNotice(result.message||result.status||"Team created!");
   setRefresh(v=>v+1);
  }catch{
   setNotice("Connection error");
  }
 }

 const selected=teams.find(t=>t.id===active);

 function create(){
  const name=window.prompt("Enter your team name");
  if(name?.trim())send("teams",{name:name.trim()});
 }

 function invite(){
  const email=window.prompt("Enter registered email");
  if(email?.trim()){
   send("teams/"+active+"/invite",{email:email.trim()});
  }
 }

 return (
 <div className="teamPanel">
  <div className="teamTools">
   <select value={active}
    aria-label="Select workspace"
    onChange={e=>onChange(Number(e.target.value))}>
    <option value={0}>👤 Personal Workspace</option>
    {teams.filter(t=>t.type==="team").map(t=>(
     <option key={t.id} value={t.id}>
      👥 {t.name}
     </option>
    ))}
   </select>

   <button onClick={create}>＋ Create Team</button>

   {selected?.role==="owner"&&selected.type==="team"&&(
    <button onClick={invite}>Invite Member</button>
   )}

   <button onClick={()=>{
    setShow(!show);
    setRefresh(v=>v+1);
   }}>
    🔔 {invites.length}
   </button>
  </div>

  {notice&&<p role="status">{notice}</p>}

  {show&&(
   <div className="inviteBox">
    <h3>Team Invitations</h3>

    {!invites.length&&<p>No pending invitations</p>}

    {invites.map(i=>(
     <article key={i.id}>
      <strong>{i.team}</strong>
      <p>{i.invited_by} invited you to join.</p>

      <button onClick={()=>
       send("invitations/"+i.id,{accept:true})
      }>Accept</button>

      <button onClick={()=>
       send("invitations/"+i.id,{accept:false})
      }>Reject</button>
     </article>
    ))}
   </div>
  )}
 </div>
 );
}
