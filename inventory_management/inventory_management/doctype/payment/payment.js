// Copyright (c) 2026, Ajish and contributors
// For license information, please see license.txt

frappe.ui.form.on("Payment", {
    invoice_type(frm){
        fetch_amount(frm)
    },
	invoice_id(frm){
        fetch_amount(frm)
    },
    paid_amount(frm){
        check_paid(frm)
    }
});
function fetch_amount(frm){
        if(!frm.doc.invoice_id || !frm.doc.invoice_type){
            frm.set_value("total_amount",0)
            return
        }
        frappe.db.get_value(
            frm.doc.invoice_type,
            frm.doc.invoice_id,
            ["amount_to_be_paid","amount_paid"],
            (r)=>{
                if(r.amount_to_be_paid){
                    frm.set_value("total_amount", r.amount_to_be_paid)
                    frm.set_value("balance", r.amount_to_be_paid-r.amount_paid)
                }
            }
        );
    }
function check_paid(frm){
    if(frm.doc.balance<frm.doc.paid_amount){
        frappe.msgprint(`Balance only ${frm.doc.balance} available`)
        frm.set_value("paid_amount",0)
    }
}