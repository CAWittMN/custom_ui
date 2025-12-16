import frappe
from erpnext.selling.doctype.quotation.quotation import make_sales_order

def after_insert(doc, method):
    try:
        print("DEBUG: after_insert hook triggered for Quotation:", doc.name)
        if not doc.custom_installation_address:
            print("ERROR: custom_installation_address is empty")
            return
        address_doc = frappe.get_doc("Address", doc.custom_installation_address)
        address_doc.custom_estimate_sent_status = "In Progress"
        address_doc.save()
    except Exception as e:
        print("ERROR in after_insert hook:", str(e))
        frappe.log_error(f"Error in estimate after_insert: {str(e)}", "Estimate Hook Error")
        
def after_save(doc, method):
    print("DEBUG: after_save hook triggered for Quotation:", doc.name)
    if doc.custom_sent and doc.custom_response:
        print("DEBUG: Quotation has been sent, updating Address status")
        address_doc = frappe.get_doc("Address", doc.custom_installation_address)
        address_doc.custom_estimate_sent_status = "Completed"
        address_doc.save()
    
def after_submit(doc, method):
    print("DEBUG: on_submit hook triggered for Quotation:", doc.name)
    if doc.custom_current_status == "Estimate Accepted":
        print("DEBUG: Creating Sales Order from accepted Estimate")
        address_doc = frappe.get_doc("Address", doc.custom_installation_address)
        address_doc.custom_estimate_sent_status = "Completed"
        address_doc.save()
        try:
            new_sales_order = make_sales_order(doc.name)
            new_sales_order.custom_requires_half_payment = doc.requires_half_payment
            new_sales_order.insert()
            print("DEBUG: Sales Order created successfully:", new_sales_order.name)
        except Exception as e:
            print("ERROR creating Sales Order from Estimate:", str(e))
            frappe.log_error(f"Error creating Sales Order from Estimate {doc.name}: {str(e)}", "Estimate on_submit Error")
