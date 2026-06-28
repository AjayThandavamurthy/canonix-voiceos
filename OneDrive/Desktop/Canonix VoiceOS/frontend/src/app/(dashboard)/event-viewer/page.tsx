import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { CheckSquare } from "lucide-react"

export default function EventviewerPage() {
  return (
    <>
      <PageHeader 
        title="Event Viewer" 
        description="Internal domain event bus logs." 
      />
      <EmptyState
        icon={CheckSquare}
        title="No event viewer yet"
        description="Configuration for event viewer will appear here."
      />
    </>
  )
}
