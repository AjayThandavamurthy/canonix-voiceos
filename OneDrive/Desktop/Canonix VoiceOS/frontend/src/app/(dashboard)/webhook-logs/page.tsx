import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Webhook } from "lucide-react"

export default function WebhooklogsPage() {
  return (
    <>
      <PageHeader 
        title="Webhook Logs" 
        description="Raw incoming webhook payloads from providers." 
      />
      <EmptyState
        icon={Webhook}
        title="No webhook logs yet"
        description="Configuration for webhook logs will appear here."
      />
    </>
  )
}
