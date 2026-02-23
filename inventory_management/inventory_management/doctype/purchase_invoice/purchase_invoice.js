// Copyright (c) 2026, Ajish and contributors
// For license information, please see license.txt

frappe.ui.form.on("Purchase Invoice", {
	purchase_order(frm) {
        if(!frm.doc.purchase_order)
            return
        frappe.call({
            method:"inventory_management.inventory_management.doctype.purchase_invoice.purchase_invoice.get_purchase_items",
            args: {
                purchase_order: frm.doc.purchase_order
            },
            callback: function(r) {
                if (r.message) {
                    frm.set_query("item", "items_purchased", function() {
                        return {
                            filters: {
                                name: ["in", r.message]
                            }
                        };
                    });
                }
            }
        });
    }
});
