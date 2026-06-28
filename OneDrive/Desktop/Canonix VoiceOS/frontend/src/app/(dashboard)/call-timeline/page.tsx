import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Activity } from "lucide-react"

export default function CalltimelinePage() {
  return (
    <>
      <PageHeader 
        title="Call Timeline" 
        description="Detailed event timeline for specific voice sessions." 
      />
      <EmptyState
        icon={Activity}
        title="No call timeline yet"
        description="Configuration for call timeline will appear here."
      />
    </>
  )
}
