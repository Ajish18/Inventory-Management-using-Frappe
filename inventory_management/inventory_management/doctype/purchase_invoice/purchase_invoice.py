# Copyright (c) 2026, Ajish and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt
class PurchaseInvoice(Document):
    def validate(self):
        self.calculate_amount()

    def on_submit(self):
        self.bin_update()
        self.update_item_quantity()
        self.update_received_order()

    def check_quantity(self,quantity,item):
        avail_qty=frappe.db.get_value("Purchase Order Table",
            {"parent": self.purchase_order, "item":item},
            ["quantity","received_quantity"],
            as_dict=True
        )
        if not avail_qty:
            return
        qty=avail_qty.received_quantity+quantity
        remaining=avail_qty.quantity-avail_qty.received_quantity

        if(qty>avail_qty.quantity):
            frappe.throw(f"{item} can be have {remaining} quantity")

    def calculate_amount(self):
        total_amount=0  
        total_qty=0
        for row in self.items_purchased:
            self.check_quantity(row.quantity,row.item)
            row.amount=row.quantity * row.price
            total_amount+=row.amount
            total_qty+=row.quantity
        self.total_amount=total_amount
        gst=flt(frappe.db.get_value(
            "Supplier",
            self.supplier_id,
            "gst"
        ))
        tax=(self.total_amount)*gst/100
        self.amount_to_be_paid=self.total_amount+tax

    def bin_update(self):
        for row in self.items_purchased:
            rec_exist=frappe.db.get_value("Bin",
                {
                    "item":row.item,
                    "warehouse":self.warehouse_name
                },
                ["name","available_quantity"],
                as_dict=True
            )
            if rec_exist is not None:
                new_quantity=rec_exist.available_quantity+row.quantity
                frappe.db.set_value(
                    "Bin",
                    rec_exist.name,
                    {"available_quantity":new_quantity}
                )
            else:
                self.create_bin(row.quantity,row.item)
    
    def create_bin(self,quantity,item):
        frappe.get_doc({
            "doctype":"Bin",
            "item":item,
            "warehouse":self.warehouse_name,
            "available_quantity":quantity
        }).insert(ignore_permissions=True)

    def update_received_order(self):
        for row in self.items_purchased:
            update_quantity=frappe.db.get_value(
                "Purchase Order Table",
                {
                    "parent":self.purchase_order,
                    "item":row.item
                },
                ["name","received_quantity"],
                as_dict=True
            )
            new_received_quantity=update_quantity.received_quantity+row.quantity
            frappe.db.set_value(
                "Purchase Order Table",
                update_quantity.name,
                "received_quantity",
                new_received_quantity
            )
    def update_item_quantity(self):
        for row in self.items_purchased:
            item_qty=frappe.db.get_value("Items", row.item, "quantity") or 0
            new_quantity=item_qty+row.quantity
            frappe.db.set_value("Items",row.item,{"quantity":new_quantity,"available":1})
    
    


@frappe.whitelist()
def get_purchase_items(purchase_order):
    items = frappe.get_doc("Purchase Order",purchase_order)
    po_items=[]
    for row in items.item_list:
        if row.quantity != row.received_quantity:
            po_items.append(row.item)
    return po_items
