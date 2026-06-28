import { Bot } from "lucide-react"
import { cn } from "@/lib/utils"

export function AppLogo({ className, showLabel = true }: { className?: string; showLabel?: boolean }) {
  return (
    <div className={cn("flex items-center gap-2 font-semibold", className)}>
      <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
        <Bot className="h-5 w-5" />
      </div>
      {showLabel && <span className="text-xl tracking-tight">Canonix</span>}
    </div>
  )
}
