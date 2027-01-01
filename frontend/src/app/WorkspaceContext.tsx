"use client";
import {createContext,useContext} from "react";

export const WorkspaceContext=createContext({
 active:0,
 onChange:(_id:number)=>{}
});

export function useWorkspace(){
 return useContext(WorkspaceContext);
}

export function workspaceHeaders(id:number):Record<string,string>{
 return id>0 ? {"X-Workspace-Id":String(id)} : {};
}
