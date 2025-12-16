import frappe
from custom_ui.db_utils import build_full_address

def after_insert(doc, method):
    print(doc.as_dict())
    if not doc.full_address:
        doc.full_address = build_full_address(doc)
        doc.save()
        