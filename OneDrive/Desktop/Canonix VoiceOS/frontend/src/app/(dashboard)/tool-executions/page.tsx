import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Activity } from "lucide-react"

export default function ToolexecutionsPage() {
  return (
    <>
      <PageHeader 
        title="Tool Executions" 
        description="View the history and results of AI tool calls." 
      />
      <EmptyState
        icon={Activity}
        title="No tool executions yet"
        description="Configuration and history for tool executions will appear here."
      />
    </>
  )
}
