import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Activity } from "lucide-react"

export default function CallsPage() {
  return (
    <>
      <PageHeader 
        title="Call Logs" 
        description="View and listen to all inbound and outbound calls." 
      />
      <EmptyState
        icon={Activity}
        title="No call logs yet"
        description="Get started by creating your first call logs."
      />
    </>
  )
}
