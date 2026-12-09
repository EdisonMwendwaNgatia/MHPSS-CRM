import frappe
from frappe.model.document import Document


class ProgrammeManagerUATFeedback(Document):
    def validate(self):
        if self.test_client_code and len(self.test_client_code.strip()) > 80:
            frappe.throw("Test client code cannot exceed 80 characters.")
        if self.issue_reference and len(self.issue_reference.strip()) > 255:
            frappe.throw("Issue reference cannot exceed 255 characters.")
