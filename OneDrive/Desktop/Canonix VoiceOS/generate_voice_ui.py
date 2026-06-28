import os

base_dir = "frontend/src/app/(dashboard)"
pages = [
    ("voice-providers", "Voice Providers", "Manage your connected voice engines (Vapi, Twilio, Retell).", "Webhook"),
    ("voice-sessions", "Voice Sessions", "Real-time overview of active and historical AI calls.", "Activity"),
    ("call-timeline", "Call Timeline", "Detailed event timeline for specific voice sessions.", "Activity"),
    ("event-viewer", "Event Viewer", "Internal domain event bus logs.", "CheckSquare"),
    ("webhook-logs", "Webhook Logs", "Raw incoming webhook payloads from providers.", "Webhook")
]

for folder, title, desc, icon in pages:
    dir_path = os.path.join(base_dir, folder)
    os.makedirs(dir_path, exist_ok=True)
    
    content = f"""import {{ PageHeader }} from "@/components/layout/PageHeader"
import {{ EmptyState }} from "@/components/layout/EmptyState"
import {{ {icon} }} from "lucide-react"

export default function {folder.replace('-', '').capitalize()}Page() {{
  return (
    <>
      <PageHeader 
        title="{title}" 
        description="{desc}" 
      />
      <EmptyState
        icon={{{icon}}}
        title="No {title.lower()} yet"
        description="Configuration for {title.lower()} will appear here."
      />
    </>
  )
}}
"""
    with open(os.path.join(dir_path, "page.tsx"), "w") as f:
        f.write(content)

print("Voice UI pages generated.")
