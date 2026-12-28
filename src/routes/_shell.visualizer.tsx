import { createFileRoute } from "@tanstack/react-router";
import { Visualizer } from "@/components/learning/Visualizer";
import { pageHead } from "@/lib/page-head";
export const Route=createFileRoute("/_shell/visualizer")({head:()=>pageHead("Algorithm Visualizer","Trace sorting and searching algorithms with interactive step-by-step execution."),component:Visualizer});
