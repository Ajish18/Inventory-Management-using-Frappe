// Copyright (c) 2026, Ajish and contributors
// For license information, please see license.txt

frappe.ui.form.on("Sales Invoice", {
	sales_order(frm) {
        if(!frm.doc.sales_order)
            return
        frappe.call({
            method:"inventory_management.inventory_management.doctype.sales_invoice.sales_invoice.get_sales_items",
            args: {
                sales_order: frm.doc.sales_order
            },
            callback: function(r) {
                if (r.message) {
                    frm.set_query("item","invoice_items", function() {
                        return {
                            filters: {
                                name: ["in", r.message]
                            }
                        };
                    });
                }
            }
        });
	},
});
frappe.ui.form.on("Sales Invoice Table", {
	warehouse(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (!row.item || !row.warehouse) return;
        frappe.call({
            method: "inventory_management.inventory_management.doctype.sales_invoice.sales_invoice.get_available_qty",
            args: {
                item: row.item,
                warehouse: row.warehouse
            },
            callback: function(r) {
                frappe.model.set_value(
                    cdt,
                    cdn,
                    "available_quantity",
                    r.message || 0
                );
            }

        });
    },
    quantity(frm,cdt,cdn){
        calculate_amount(frm,cdt,cdn)
    },
    item(frm,cdt,cdn){
        calculate_amount(frm,cdt,cdn)
    },
    invoice_items_remove(frm,cdt,cdn){
        let sum=0;
        frm.doc.order_items.forEach(row => {
            sum+=row.amount;
        });
        frm.set_value("total_amount",sum)
    }
});
function calculate_amount(frm, cdt,cdn){
        let row=locals[cdt][cdn]
        if (!row.item){
            frappe.model.set_value(cdt,cdn,"quantity",0)
            frappe.model.set_value(cdt,cdn,"item","")
            frappe.model.set_value(cdt,cdn,"warehouse","")
            frappe.model.set_value(cdt,cdn,"available_quantity",0)
        }
        else if (row.available_quantity<row.quantity){
            frappe.msgprint(`${row.item} is only ${row.available_quantity} quantity available`);
            frappe.model.set_value(cdt,cdn,"quantity",0)
        }
        else{
            let amount=row.quantity*row.price
            frappe.model.set_value(cdt,cdn,"amount",amount)
        }
        let sum=0;
        frm.doc.invoice_items.forEach(row => {
            sum+=row.amount;
        });
        frm.set_value("total_amount",sum)
    }