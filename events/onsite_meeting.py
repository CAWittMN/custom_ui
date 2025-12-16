import frappe

def after_insert(doc, method):
    print("DEBUG: After Insert Triggered for On-Site Meeting")
    print("DEBUG: Updating on-site meeting status in Address")
    if doc.address and not doc.end_time and not doc.start_time:
        address_doc = frappe.get_doc("Address", doc.address)
        address_doc.custom_onsite_meeting_scheduled = "In Progress"
        address_doc.save()
        
def after_save(doc, method):
    print("DEBUG: After Save Triggered for On-Site Meeting")
    if doc.status == "Completed":
        print("DEBUG: Meeting marked as Completed, updating Address status")
        address_doc = frappe.get_doc("Address", doc.address)
        address_doc.custom_onsite_meeting_scheduled = "Completed"
        address_doc.save()
        return
    if doc.status != "Scheduled" and doc.start_time and doc.end_time:
        doc.status = "Scheduled"
        doc.save()