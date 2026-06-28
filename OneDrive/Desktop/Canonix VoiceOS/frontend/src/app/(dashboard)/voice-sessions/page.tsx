import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Activity } from "lucide-react"

export default function VoicesessionsPage() {
  return (
    <>
      <PageHeader 
        title="Voice Sessions" 
        description="Real-time overview of active and historical AI calls." 
      />
      <EmptyState
        icon={Activity}
        title="No voice sessions yet"
        description="Configuration for voice sessions will appear here."
      />
    </>
  )
}
