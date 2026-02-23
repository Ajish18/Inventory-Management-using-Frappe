# Copyright (c) 2026, Ajish and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Items(Document):
	def before_save(self):
		profit_percent=self.profit_percentage
		profit=self.price*profit_percent/100
		self.selling_price=profit+self.price