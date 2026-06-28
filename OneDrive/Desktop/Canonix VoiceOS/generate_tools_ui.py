import os

base_dir = "frontend/src/app/(dashboard)"
pages = [
    ("tools", "Tool Registry", "Enable and configure tools for your AI agents.", "Bot"),
    ("tool-executions", "Tool Executions", "View the history and results of AI tool calls.", "Activity"),
    ("audit-log", "Audit Log", "Immutable record of all business logic executions.", "CheckSquare"),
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
        description="Configuration and history for {title.lower()} will appear here."
      />
    </>
  )
}}
"""
    with open(os.path.join(dir_path, "page.tsx"), "w") as f:
        f.write(content)

print("Tool Engine UI pages generated.")
