import frappe
from custom_ui.db_utils import build_error_response, build_success_response

@frappe.whitelist()
def get_address_by_full_address(full_address):
    """Get address by full_address, including associated contacts."""
    print(f"DEBUG: get_address_by_full_address called with full_address: {full_address}")
    try:
        address = frappe.get_doc("Address", {"full_address": full_address}).as_dict()
        customer_exists = frappe.db.exists("Customer", address.get("custom_customer_to_bill"))
        doctype = "Customer" if customer_exists else "Lead"
        name = ""
        if doctype == "Customer":
            name = address.get("custom_customer_to_bill")
        else:
            ## filter through links for one with doctype Lead
            lead_links = address.get("links", [])
            print(f"DEBUG: lead_links: {lead_links}")
            lead_name = [link.link_name for link in lead_links if link.link_doctype == "Lead"]
            name = lead_name[0] if lead_name else ""
        address["customer"] = frappe.get_doc(doctype, name).as_dict()
        contacts = []
        for contact_link in address.custom_linked_contacts:
            contact_doc = frappe.get_doc("Contact", contact_link.contact)
            contacts.append(contact_doc.as_dict())
        address["contacts"] = contacts
        return build_success_response(address)
    except Exception as e:
        return build_error_response(str(e), 500)

@frappe.whitelist()
def get_address(address_name):
    """Get a specific address by name."""
    try:
        address = frappe.get_doc("Address", address_name)
        return build_success_response(address.as_dict())
    except Exception as e:
        return build_error_response(str(e), 500)

@frappe.whitelist()
def get_contacts_for_address(address_name):
    """Get contacts linked to a specific address."""
    try:
        address = frappe.get_doc("Address", address_name)
        contacts = []
        for contact_link in address.custom_linked_contacts:
            contact = frappe.get_doc("Contact", contact_link.contact)
            contacts.append(contact.as_dict())
        return build_success_response(contacts)
    except Exception as e:
        return build_error_response(str(e), 500)

@frappe.whitelist()
def get_addresses(fields=["*"], filters={}):
    """Get addresses with optional filtering."""
    if isinstance(fields, str):
        import json
        fields = json.loads(fields)
    if isinstance(filters, str):
        import json
        filters = json.loads(filters)
    if fields[0] != "*" and len(fields) == 1:
        pluck = fields[0]
        fields = None
    print(f"Getting addresses with fields: {fields} and filters: {filters} and pluck: {pluck}")
    try:
        addresses = frappe.get_all(
            "Address",
            fields=fields,
            filters=filters,
            order_by="address_line1 desc",
            pluck=pluck
        )
        return build_success_response(addresses)
    except Exception as e:
        frappe.log_error(message=str(e), title="Get Addresses Failed")
        return build_error_response(str(e), 500)