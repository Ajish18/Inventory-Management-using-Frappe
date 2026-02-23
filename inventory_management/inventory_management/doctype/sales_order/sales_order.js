// Copyright (c) 2026, Ajish and contributors
// For license information, please see license.txt

frappe.ui.form.on("Sales Order Table", {
    quantity(frm,cdt,cdn){
        calculate_amount(frm,cdt,cdn)
    },
    item(frm,cdt,cdn){
        calculate_amount(frm,cdt,cdn)
    },
    order_items_remove(frm,cdt,cdn){
        let sum=0;
        let row=locals[cdt][cdn]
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
            frappe.model.set_value(cdt,cdn,"amount",0)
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
        frm.doc.order_items.forEach(row => {
            sum+=row.amount;
        });
        frm.set_value("total_amount",sum)
    }

frappe.ui.form.on('Sales Order', {
    refresh: function(frm) {
    frm.add_custom_button('Sales invoice', () => {
        frappe.new_doc('Sales Invoice', {
        sales_order: frm.doc.name
    });
    })
}
})