import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Webhook } from "lucide-react"

export default function VoiceprovidersPage() {
  return (
    <>
      <PageHeader 
        title="Voice Providers" 
        description="Manage your connected voice engines (Vapi, Twilio, Retell)." 
      />
      <EmptyState
        icon={Webhook}
        title="No voice providers yet"
        description="Configuration for voice providers will appear here."
      />
    </>
  )
}
