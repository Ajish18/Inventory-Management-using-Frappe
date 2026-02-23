# Copyright (c) 2026, Ajish and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt

class SalesInvoice(Document):
    def before_save(self):
        self.check_duplicate()
        self.calculate_amount()
    def on_submit(self):
        self.update_bin()
        self.update_item_quantity()
    def check_received_quantity(self,item,quantity):
        avail_qty=frappe.db.get_value(
            "Sales Order Table",
            {"parent":self.sales_order,"item":item},
            ["quantity","received_items"],
            as_dict=True
        )
        new_received=avail_qty.received_items+quantity
        if(new_received>avail_qty.quantity):
            balance=avail_qty.quantity-avail_qty.received_items
            frappe.throw(f"{item} can sell only {balance} Quantity")
        else:
            frappe.db.set_value(
                "Sales Order Table",
                {"parent":self.sales_order,"item":item},
                "received_items",new_received,
            )
                
    def check_duplicate(self):
        item_set=set()
        for row in self.invoice_items:
            item_list=(row.item, row.warehouse)
            if(item_list in item_set):
                frappe.throw(f"No. {row.idx} is duplicated")
            else:
                item_set.add(item_list)
    
    def calculate_amount(self):
        gst=frappe.db.get_value("Company", self.company, "gst")
        tax=self.total_amount*gst/100
        self.amount_to_be_paid=(self.total_amount+tax)

    def update_bin(self):
        for row in self.invoice_items:
            self.check_received_quantity(row.item,row.quantity)
            exist=frappe.db.get_value(
                "Bin",
                {"item":row.item,"warehouse":row.warehouse},
                "available_quantity"
            ) or 0
            new_quantity=exist-row.quantity
            frappe.db.set_value(
                "Bin",
                {"item":row.item,"warehouse":row.warehouse},
                "available_quantity",new_quantity
            )
    def update_item_quantity(self):
        for row in self.invoice_items:
            item_qty=frappe.db.get_value("Items",row.item,"quantity")
            new_qty=item_qty-row.quantity
            frappe.db.set_value("Items",row.item,"quantity",new_qty)
            if new_qty<=0:
                frappe.db.set_value("Items",row.item,"available",0)
    
    def on_cancel(self):
        for row in self.invoice_items:
            bin=frappe.db.get_value("Bin",{row.item,row.warehouse},"available_quantity")
            bin+=row.quantity
            frappe.db.set_value("Bin",{row.item,row.warehouse},"available_quantity",bin)
            items=frappe.db.get_value("Items", row.item,"quantity")
            items+=row.quantity
            frappe.db.set_value("Items",row.item,{"quantity":items,"available":1})

@frappe.whitelist()
def get_sales_items(sales_order):
    items = frappe.get_doc("Sales Order",sales_order)
    sales_items=[]
    for row in items.order_items:
        if row.quantity != row.received_items:
            sales_items.append(row.item)
    return sales_items

@frappe.whitelist()
def get_available_qty(item, warehouse):
    qty = frappe.db.get_value(
        "Bin",
        {
            "item": item,
            "warehouse": warehouse
        },
        "available_quantity"
    )
    return qty or 0
