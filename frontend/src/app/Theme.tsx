"use client";
import {useState,useEffect} from "react";

const themes=[
 ["sakura","🌸 Sakura Morning"],
 ["blue","☁️ Blue Serenity"],
 ["sunset","🌅 Golden Sunset"],
 ["night","🌙 Midnight Dream"]
];

export default function Theme(){
 const [theme,setTheme]=useState("sunset");

 useEffect(()=>{
  const saved=localStorage.getItem("taskora-theme");
  if(saved){
   document.body.dataset.theme=saved;
   setTheme(saved);
  }
 },[]);

 function change(value:string){
  setTheme(value);
  document.body.dataset.theme=value;
  localStorage.setItem("taskora-theme",value);
 }

 return (
 <>
  <select className="themePicker"
   aria-label="Choose theme"
   value={theme}
   onChange={e=>change(e.target.value)}>
   {themes.map(([id,label])=>(
    <option key={id} value={id}>{label}</option>
   ))}
  </select>

  <div className="scenery" aria-hidden="true">
   {Array.from({length:24},(_,i)=>(
    <i key={i} className={"particle "+theme}
     style={{
      left:`${(i*37)%100}%`,
      top:`${(i*23)%75}%`,
      animationDelay:`-${i*1.7}s`,
      animationDuration:`${8+i%7}s`
     }}/>
   ))}
  </div>
 </>
 );
}
