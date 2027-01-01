"use client";
import Register from "./Register";
import Dashboard from "./Dashboard";

import { useState } from "react";
import { CheckSquare, ArrowRight } from "lucide-react";

export default function Home() {
  const [register,setRegister]=useState(false);
  const [email,setEmail] = useState("");
  const [password,setPassword] = useState("");
  const [error,setError] = useState("");
  const [loading,setLoading] = useState(false);
  const [name,setName] = useState("");

  async function login(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await fetch("/api/login", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({email,password})
      });
      const data = await res.json();
      if(!res.ok){
        setError("Invalid email or password");
        return;
      }
      sessionStorage.setItem("token",data.access_token);
      sessionStorage.setItem("name",data.name);
      setName(data.name);
      setPassword("");
    } catch {
      setError("Unable to connect to server");
    } finally {
      setLoading(false);
    }
  }

  if(register) return <Register back={()=>setRegister(false)}/>;
  if(name) return <Dashboard name={name}/>;
  return (
    <main className="min-h-screen flex items-center justify-center bg-linear-to-br from-violet-100 via-purple-50 to-pink-100 p-5">
      <section className="bg-white w-full max-w-md rounded-3xl shadow-xl shadow-violet-200/50 p-9">
        <div className="flex items-center gap-2 text-violet-600 mb-10">
          <CheckSquare size={32}/>
          <span className="text-2xl font-bold">Taskora</span>
        </div>
        <h1 className="text-3xl font-bold tracking-tight">
          Welcome back!
        </h1>
        <p className="text-gray-500 mt-2 mb-8">
          Sign in to organize your day.
        </p>
        <form onSubmit={login} className="space-y-5">
          <label className="block text-sm font-medium">
            Email address
            <input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={e=>setEmail(e.target.value)}
              required
              className="mt-2 border border-gray-200 rounded-xl p-3.5 w-full"
            />
          </label>
          <label className="block text-sm font-medium">
            Password
            <input
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={e=>setPassword(e.target.value)}
              required
              className="mt-2 border border-gray-200 rounded-xl p-3.5 w-full"
            />
          </label>
          {error && <p role="alert" className="text-red-500 text-sm">{error}</p>}
          <button
            disabled={loading}
            className="w-full bg-violet-600 hover:bg-violet-700 text-white rounded-xl py-3.5 font-semibold flex items-center justify-center gap-2 transition disabled:opacity-60"
          >
            {loading ? "Signing in..." : "Sign in"}
            <ArrowRight size={18}/>
          </button>
        </form>
        <div className="switchAuth">Don&apos;t have an account? <button onClick={()=>setRegister(true)}>Sign up</button></div>
        <p className="text-center text-gray-400 text-xs mt-8">
          Taskora · Make every task count.
        </p>
      </section>
    </main>
  );
}
