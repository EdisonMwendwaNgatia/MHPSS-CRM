import frappe


def execute():
	frappe.db.sql(
		"""
		UPDATE `tabBaseline Survey`
		SET review_status = CASE
			WHEN status IN ('Completed', 'Declined') THEN 'Awaiting Review'
			ELSE 'Pending Client'
		END
		WHERE review_status = 'Not Required'
		"""
	)
