import frappe

def after_insert(doc, method):
    print(doc.as_dict())
    # Create Invoice and Project from Sales Order
    