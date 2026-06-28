import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Webhook } from "lucide-react"

export default function IntegrationsPage() {
  return (
    <>
      <PageHeader 
        title="Integrations" 
        description="Connect third-party tools like Google Calendar or Stripe." 
      />
      <EmptyState
        icon={Webhook}
        title="No integrations yet"
        description="Get started by creating your first integrations."
      />
    </>
  )
}
