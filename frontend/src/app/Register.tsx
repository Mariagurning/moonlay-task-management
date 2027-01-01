"use client";
import {useState} from "react";
import {CheckSquare} from "lucide-react";

export default function Register({
 back
}:{back:()=>void}){
 const [error,setError]=useState("");
 const [loading,setLoading]=useState(false);
 const [success,setSuccess]=useState(false);

 async function submit(e:React.FormEvent<HTMLFormElement>){
  e.preventDefault();
  const data=Object.fromEntries(
   new FormData(e.currentTarget)
  );
  setLoading(true);
  setError("");
  try{
   const res=await fetch("/api/register",{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify(data)
   });
   const result=await res.json();

   if(!res.ok){
    setError(typeof result.detail==="string"
     ?result.detail:"Please check your input");
    return;
   }
   setSuccess(true);
  }catch{
   setError("Unable to connect to server");
  }finally{
   setLoading(false);
  }
 }

 return (
 <main>
  <section className="registerCard">
   <div>
    <CheckSquare size={32}/> Taskora
   </div>
   <h1>Create account</h1>
   <p>Start organizing your day with us.</p>

   {success?(
    <p role="status">✅ Account created! You can sign in now.</p>
   ):(
   <form onSubmit={submit}>
    <label>Full name
     <input name="name" required minLength={2}
      maxLength={100} placeholder="Your full name"/>
    </label>
    <label>Email address
     <input name="email" type="email" required
      maxLength={150} placeholder="Your email"/>
    </label>
    <label>Password
     <input type="password" name="password"
      minLength={8} maxLength={128} required
      placeholder="Minimum 8 characters"/>
    </label>
    <label>Confirm password
     <input type="password" name="confirm_password"
      minLength={8} maxLength={128} required
      placeholder="Repeat your password"/>
    </label>

    {error&&<p role="alert">{error}</p>}

    <button disabled={loading}>
     {loading?"Creating account...":"Create Account →"}
    </button>
   </form>
   )}
   <div className="switchAuth">
    Already have an account?
    <button onClick={back}>Sign in</button>
   </div>
  </section>
 </main>
 );
}
