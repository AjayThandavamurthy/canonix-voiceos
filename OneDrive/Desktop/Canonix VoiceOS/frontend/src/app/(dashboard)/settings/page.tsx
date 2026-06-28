import { PageHeader } from "@/components/layout/PageHeader"
import { SectionCard } from "@/components/ui-custom/SectionCard"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"

export default function SettingsPage() {
  return (
    <>
      <PageHeader title="Settings" description="Manage your organization profile and preferences." />
      <div className="space-y-6">
        <SectionCard title="Organization Profile" description="Update your public facing business details.">
          <form className="space-y-4 max-w-2xl">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label>Business Name</Label>
                <Input defaultValue="Acme Corp" />
              </div>
              <div className="space-y-2">
                <Label>Industry</Label>
                <Input defaultValue="Healthcare" />
              </div>
            </div>
            <div className="space-y-2">
              <Label>Description</Label>
              <Textarea placeholder="A brief description of your business" />
            </div>
          </form>
        </SectionCard>
      </div>
    </>
  )
}
