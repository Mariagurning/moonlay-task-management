"use client";
import {useWorkspace,workspaceHeaders} from "./WorkspaceContext";
import {useState,useEffect,useRef} from "react";
import {Bot,Send,X} from "lucide-react";

export default function Chatbot(){
 const {active}=useWorkspace();
 const [open,setOpen]=useState(false);
 const [text,setText]=useState("");
 const [loading,setLoading]=useState(false);
 const bottom=useRef<HTMLDivElement>(null);

 const [messages,setMessages]=useState([
  {role:"bot",text:"Hai! Aku Taskora AI ✨ Ada yang ingin kamu ketahui tentang tugasmu?"}
 ]);

 useEffect(()=>{
  bottom.current?.scrollIntoView({behavior:"smooth"});
 },[messages,open]);

 async function send(){
  if(!text.trim()||loading)return;
  const question=text.trim();
  setMessages(m=>[...m,{role:"user",text:question}]);
  setText("");
  setLoading(true);

  try{
   const res=await fetch("/api/chat",{
    method:"POST",
    headers:{
     "Content-Type":"application/json",
     ...workspaceHeaders(active),Authorization:"Bearer "+sessionStorage.getItem("token")
    },
    body:JSON.stringify({question})
   });
   const data=await res.json();
   if(!res.ok)throw new Error();
   setMessages(m=>[...m,{role:"bot",text:data.answer}]);
  }catch{
   setMessages(m=>[...m,{
    role:"bot",
    text:"Maaf, aku belum bisa menjawab. Coba lagi ya."
   }]);
  }finally{
   setLoading(false);
  }
 }

 return (
 <>
 <button className="aiToggle"
  aria-label="Open Taskora AI"
  onClick={()=>setOpen(!open)}>
  <Bot size={26}/> Taskora AI
 </button>

 {open&&(
 <div className="aiWindow">
  <div className="aiHeader">
   <Bot/> Taskora AI ✨
   <button aria-label="Close chat" onClick={()=>setOpen(false)}>
    <X size={20}/>
   </button>
  </div>

  <div className="aiMessages">
   {messages.map((m,i)=>(
    <div key={i} className={"bubble "+m.role}>
     {m.text}
    </div>
   ))}
   {loading&&<div className="bubble bot">
    Sedang mengetik...
   </div>}
   <div ref={bottom}/>
  </div>

  <div className="aiInput">
   <input placeholder="Tanyakan tugasmu..."
    value={text} maxLength={400}
    onChange={e=>setText(e.target.value)}
    onKeyDown={e=>{
     if(e.key==="Enter")send();
    }}/>
   <button aria-label="Send" onClick={send} disabled={loading}>
    <Send size={18}/>
   </button>
  </div>
 </div>
 )}
 </>
 );
}
