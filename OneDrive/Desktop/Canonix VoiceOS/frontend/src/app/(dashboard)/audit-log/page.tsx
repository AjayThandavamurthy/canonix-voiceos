import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { CheckSquare } from "lucide-react"

export default function AuditlogPage() {
  return (
    <>
      <PageHeader 
        title="Audit Log" 
        description="Immutable record of all business logic executions." 
      />
      <EmptyState
        icon={CheckSquare}
        title="No audit log yet"
        description="Configuration and history for audit log will appear here."
      />
    </>
  )
}
