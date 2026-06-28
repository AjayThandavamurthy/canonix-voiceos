import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Bot } from "lucide-react"

export default function ToolsPage() {
  return (
    <>
      <PageHeader 
        title="Tool Registry" 
        description="Enable and configure tools for your AI agents." 
      />
      <EmptyState
        icon={Bot}
        title="No tool registry yet"
        description="Configuration and history for tool registry will appear here."
      />
    </>
  )
}
