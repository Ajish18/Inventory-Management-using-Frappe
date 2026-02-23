# Copyright (c) 2026, Ajish and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Payment(Document):
	def on_submit(self):
		if(self.paid==0):
			frappe.throw("Payment Incomplete")
		if(self.invoice_type=="Sales Invoice"):
			self.sales_invoice_payment()
		if(self.invoice_type=="Purchase Invoice"):
			self.purchase_invoice_payment()
	def sales_invoice_payment(self):
		pay=frappe.db.get_value("Sales Invoice", self.invoice_id,["amount_paid","payment_status"], as_dict=True)
		new_paid=pay.amount_paid+self.paid_amount
		if(new_paid==self.total_amount):
			frappe.db.set_value(
				"Sales Invoice",
				self.invoice_id,
				{"amount_paid":new_paid,
				"payment_status":"Fully Paid"
				})
		else:
			frappe.db.set_value(
				"Sales Invoice",
				self.invoice_id,
				{
					"amount_paid":new_paid,
					"payment_status":"Partially Paid"
				}
			)
	def purchase_invoice_payment(self):
		pay=frappe.db.get_value("Purchase Invoice", self.invoice_id,["amount_paid","payment_status"], as_dict=True)
		new_paid=pay.amount_paid+self.paid_amount
		if(new_paid==self.total_amount):
			frappe.db.set_value(
				"Purchase Invoice",
				self.invoice_id,
				{"amount_paid":new_paid,
				"payment_status":"Fully Paid"
				})
		else:
			frappe.db.set_value(
				"Purchase Invoice",
				self.invoice_id,
				{
					"amount_paid":new_paid,
					"payment_status":"Partially Paid"
				}
			)


