import re

import frappe
from frappe import _
from frappe.utils import get_datetime, get_url, now_datetime

from krcti_mhpss.api.counsellor import _client_for_user, _flag
from krcti_mhpss.api.oversight import notify_programme_managers
from krcti_mhpss.utils import ADMIN_ROLE, COUNSELLOR, KRCTI_PM, WOC_PM, calculate_age, is_admin, is_counsellor, require_roles

CLIENT_TEXT = (
    "full_name", "phone_number", "email", "gender", "disability_type", "institution", "institution_county", "course_programme",
    "study_program", "study_programme", "county_location", "programme_stream", "referral_source", "referral_source_other",
)
CLIENT_NUMBERS = ("year_of_study",)
CLIENT_DATES = ("date_of_birth",)
CLIENT_CHECKS = ("disability_status", "refugee_status")
CLIENT_EDIT = CLIENT_TEXT + CLIENT_NUMBERS + CLIENT_DATES + CLIENT_CHECKS
CLIENT_CREATE = CLIENT_EDIT
CASE_STATUSES = ("Active", "Follow-Up Pending", "Closed")

BASELINE_SHORT = (
	"wellbeing_self_rating", "stress_frequency", "support_availability", "coping_ability", "coping_behaviour", "preferred_support_type",
	"marital_status", "conflict_exposure", "has_children", "family_status", "family_abandonment_neglect", "domestic_abuse_victim", "prior_mhpss_participation",
)
BASELINE_LONG = ("declined_reason", "main_concerns", "main_concerns_other", "coping_behaviour_other", "exposure_details", "future_goals", "additional_support_needs", "children_ages", "prior_mhpss_experience")
BASELINE_NUMBERS = ("dependants", "number_of_children")
BASELINE_CHECKS = ("interest_in_support", "willingness_for_followup")
BASELINE_ALLOWED = ("consent",) + BASELINE_SHORT + BASELINE_LONG + BASELINE_NUMBERS + BASELINE_CHECKS

APPOINTMENT_FIELDS = ("date_time", "duration_minutes", "session_type", "mode_of_contact", "location", "notes")
APPOINTMENT_DETAIL = (
    "name", "client_id", "client_name", "scholar_code", "counsellor_id", "counsellor_name", "date_time", "end_time",
    "duration_minutes", "session_type", "mode_of_contact", "location", "notes", "status",
    "session_details", "pss_adequately_addressed", "participant_challenges", "counsellor_challenges", "presenting_issues", "other_presenting_issue", "interventions_applied",
    "linkages", "linkage_other", "linkage_description", "linkage_comments", "referrals_made", "urgency_level", "risk_assessment", "needs_follow_up", "next_follow_up_date", "follow_up_plan",
    "progress_previous_goals", "followup_goals_discussed", "followup_challenges", "followup_new_issues_present", "followup_new_issues", "followup_new_presenting_issues",
    "followup_evident_changes_present", "followup_evident_changes", "followup_coping_support", "followup_support_effectiveness",
    "followup_additional_support", "followup_mood_affect", "followup_mood_other", "followup_wellbeing_rating", "followup_stress_frequency", "followup_engagement_level",
    "followup_risk_concerns", "counsellor_observations", "followup_recommendations", "followup_takeaways",
    "next_session_focus", "followup_action", "audio_recording",
)


def _referral_rows(appointment_name):
    rows = frappe.get_all(
        "Appointment Referral",
        filters={"parent": appointment_name, "parenttype": "Appointment", "parentfield": "referral_history"},
        fields=["name", "from_counsellor", "to_counsellor", "reason", "referred_on"],
        order_by="idx asc",
    )
    for row in rows:
        row["from_name"] = frappe.db.get_value("User", row.from_counsellor, "full_name") or row.from_counsellor
        row["to_name"] = frappe.db.get_value("User", row.to_counsellor, "full_name") or row.to_counsellor
    return rows
SESSION_RECORD_TEXT = (
    "session_details", "participant_challenges", "counsellor_challenges", "presenting_issues", "other_presenting_issue", "interventions_applied",
    "linkages", "linkage_other", "linkage_description", "linkage_comments", "risk_assessment", "needs_follow_up", "next_follow_up_date", "follow_up_plan", "progress_previous_goals",
    "followup_goals_discussed", "followup_challenges", "followup_new_issues_present", "followup_new_issues", "followup_new_presenting_issues", "followup_evident_changes_present", "followup_evident_changes",
    "followup_coping_support", "followup_support_effectiveness", "followup_additional_support",
    "followup_mood_other", "counsellor_observations", "followup_recommendations", "followup_takeaways",
    "next_session_focus", "followup_action",
)
SESSION_RECORD_REQUIRED = (
    "session_details", "presenting_issues", "interventions_applied", "risk_assessment", "follow_up_plan",
)
SESSION_URGENCY_LEVELS = ("Low", "Moderate", "High", "Immediate")
SESSION_YN_FIELDS = {"pss_adequately_addressed": ("Yes", "No")}
FOLLOWUP_SELECT_FIELDS = {
    "followup_mood_affect": ("Stable", "Improved", "Low", "Anxious", "Withdrawn", "Other"),
    "followup_engagement_level": ("Active", "Moderate", "Passive"),
    "followup_risk_concerns": ("None", "Mild", "Moderate", "High"),
    "followup_wellbeing_rating": ("Very good", "Good", "Fair", "Poor", "Very poor"),
    "followup_stress_frequency": ("Never", "Sometimes", "Often", "Almost always"),
}
FOLLOWUP_YN_FIELDS = {
    "followup_new_issues_present": ("Yes", "No"),
    "followup_evident_changes_present": ("Yes", "No"),
    "followup_new_presenting_issues": ("Yes", "No"),
}
PRESENTING_ISSUES = (
    "Substance-Related and Addictive Disorders", "Anxiety Disorders", "Trauma and Stressor-Related Disorders",
    "GBV / safeguarding issues", "Depressive Disorders", "Other Presenting Issues",
)
SESSION_LINKAGES = (
    "Psychosocial support", "Medical care", "GBV / safeguarding support", "Social or family support",
    "Financial assistance or social protection", "Education or school support", "Legal support", "Other",
)


def _issue_list(value):
    if isinstance(value, str):
        try:
            parsed = frappe.parse_json(value)
        except Exception:
            parsed = None
        values = parsed if isinstance(parsed, list) else [value]
    elif isinstance(value, list):
        values = value
    else:
        values = []
    normalized = list(dict.fromkeys(str(item).strip() for item in values if str(item).strip()))
    if any(item not in PRESENTING_ISSUES for item in normalized):
        frappe.throw(_("Choose valid presenting issues."))
    return frappe.as_json(normalized) if normalized else ""


def _choice_list(value, allowed, label):
    if isinstance(value, str):
        try:
            parsed = frappe.parse_json(value)
        except Exception:
            parsed = None
        values = parsed if isinstance(parsed, list) else [value]
    elif isinstance(value, list):
        values = value
    else:
        values = []
    normalized = list(dict.fromkeys(str(item).strip() for item in values if str(item).strip()))
    if any(item not in allowed for item in normalized):
        frappe.throw(_("Choose valid {0}.").format(label))
    return frappe.as_json(normalized) if normalized else ""


def _data(value):
    value = frappe.parse_json(value) if isinstance(value, str) else value
    if not isinstance(value, dict):
        frappe.throw(_("Invalid data."))
    return value


def _only(data, allowed):
    unknown = sorted(set(data) - set(allowed))
    if unknown:
        frappe.throw(_("These fields cannot be set: {0}").format(", ".join(unknown)))


def _short(value, what, limit=140):
    text = " ".join(str(value if value is not None else "").split())
    if len(text) > limit:
        frappe.throw(_("{0} is too long.").format(what))
    return text


def _long(value, what, limit=2000):
    text = str(value if value is not None else "").strip()
    if len(text) > limit:
        frappe.throw(_("{0} is too long.").format(what))
    return text


def _int(value, what):
    if value in (None, ""):
        return None
    try:
        return int(float(value))
    except (TypeError, ValueError):
        frappe.throw(_("Enter a number for {0}.").format(what))


def _when(value):
    if not value:
        frappe.throw(_("Choose the date and time."))
    try:
        return str(get_datetime(value))
    except Exception:
        frappe.throw(_("Enter a valid date and time."))


# ------------------------------------------------------------- clients


@frappe.whitelist()
def client_master_options():
    """Active institution, course, and programme options for client forms."""
    require_roles(COUNSELLOR, ADMIN_ROLE, KRCTI_PM, WOC_PM)
    return {
        "institutions": frappe.get_list("Institution", filters={"is_active": 1}, pluck="name", order_by="name asc", limit_page_length=0),
        "courses": frappe.get_list("Course Programme", filters={"is_active": 1}, pluck="name", order_by="name asc", limit_page_length=0),
        "programmes": frappe.get_list("Study Programme", filters={"is_active": 1}, pluck="name", order_by="name asc", limit_page_length=0),
    }


@frappe.whitelist(methods=["POST"])
def save_client(name=None, data=None):
    """Register a client, or update one. Only the listed fields are accepted."""
    require_roles(COUNSELLOR, ADMIN_ROLE)
    data = _data(data)

    if name:
        doc = _client_for_user(name)
        _only(data, CLIENT_EDIT)  # the code, the counsellor and the case status are not editable here
        previous_email = doc.email or ""
    else:
        if is_admin() and not is_counsellor():
            frappe.throw(_("Register clients while logged in as a counsellor."))
        _only(data, CLIENT_CREATE)
        doc = frappe.new_doc("Client")

    for key in CLIENT_TEXT:
        if key in data:
            doc.set(key, _short(data[key], key.replace("_", " ")))
    for key in CLIENT_NUMBERS:
        if key in data:
            doc.set(key, _int(data[key], key.replace("_", " ")))
    for key in CLIENT_DATES:
        if key in data:
            doc.set(key, _short(data[key], key.replace("_", " ")))
    for key in CLIENT_CHECKS:
        if key in data:
            doc.set(key, 1 if data[key] else 0)

    doc.save() if name else doc.insert()
    if name and previous_email != (doc.email or ""):
        from krcti_mhpss.permissions import write_audit_log
        write_audit_log("Client email updated", doc.name, "Client management", details=f"previous={previous_email or 'empty'}; current={doc.email or 'empty'}")
    return {"name": doc.name}


def refresh_client_ages():
    """Refresh stored ages from date of birth; profile and analysis APIs calculate live ages too."""
    clients = frappe.get_all("Client", filters={"date_of_birth": ["is", "set"]}, fields=["name", "date_of_birth", "age"], limit=0)
    changed = 0
    for client in clients:
        age = calculate_age(client.date_of_birth)
        if age != client.age:
            frappe.db.set_value("Client", client.name, "age", age, update_modified=False)
            changed += 1
    return changed


@frappe.whitelist()
def programme_counsellors():
    """Return active counsellors available for programme-manager assignment."""
    from krcti_mhpss.api.oversight import programme_counsellors as list_counsellors
    return [row for row in list_counsellors() if row.enabled]


@frappe.whitelist(methods=["POST"])
def register_programme_client(data=None, assigned_counsellor=None):
    """Register a client for a programme manager; counsellor assignment follows verified baseline review."""
    require_roles(KRCTI_PM, WOC_PM)
    data = _data(data)
    _only(data, CLIENT_CREATE)
    email = str(data.get("email") or "").strip().lower()
    if email and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        frappe.throw(_("Enter a valid email address or leave it blank."))
    doc = frappe.new_doc("Client")
    for key in CLIENT_TEXT:
        if key in data:
            doc.set(key, _short(data[key], key.replace("_", " ")))
    for key in CLIENT_NUMBERS:
        if key in data:
            doc.set(key, _int(data[key], key.replace("_", " ")))
    for key in CLIENT_DATES:
        if key in data:
            doc.set(key, _short(data[key], key.replace("_", " ")))
    for key in CLIENT_CHECKS:
        if key in data:
            doc.set(key, 1 if data[key] else 0)
    doc.assigned_counsellor = None
    doc.insert(ignore_permissions=True)
    return {"name": doc.name, "assigned_counsellor": None}


@frappe.whitelist()
def client_registration_settings():
    require_roles(COUNSELLOR, KRCTI_PM, WOC_PM, ADMIN_ROLE)
    from krcti_mhpss.utils import get_active_cohort

    return {"active_cohort": get_active_cohort()}


@frappe.whitelist(methods=["POST"])
def set_case_status(name=None, status=None):
    require_roles(COUNSELLOR, ADMIN_ROLE)
    if status not in CASE_STATUSES:
        frappe.throw(_("Choose Active, Follow-Up Pending or Closed."))
    doc = _client_for_user(name)
    if doc.case_status == "Closed" and status != "Closed" and not is_admin():
        frappe.throw(_("Only the System Administrator can re-open a closed case."))
    doc.case_status = status
    doc.save()  # closing needs a completed Termination session, and the model checks it
    return {"case_status": doc.case_status}


# ---------------------------------------------------------- baseline


@frappe.whitelist(methods=["POST"])
def record_baseline(client=None, data=None):
    """The status and the who-and-when stamps are set here, never taken from the request."""
    require_roles(COUNSELLOR)
    owner = _client_for_user(client)
    if owner.case_status == "Closed":
        frappe.throw(_("Closed cases are read-only."))
    if frappe.db.exists("Baseline Survey", {"client_id": owner.name, "review_status": ["!=", "Rejected"]}):
        frappe.throw(_("A baseline survey has already been submitted for this client."))
    data = _data(data)
    _only(data, BASELINE_ALLOWED)
    if data.get("consent") not in ("Consented", "Declined"):
        frappe.throw(_("Record whether the client consented."))
    concerns = [item.strip() for item in str(data.get("main_concerns") or "").split(",")]
    if data.get("consent") == "Consented" and "Other" in concerns and not _long(
        data.get("main_concerns_other"), _("The other concern")
    ):
        frappe.throw(_("Describe the other concern."))
    if data.get("consent") == "Consented" and data.get("has_children") == "Yes":
        child_count = _int(data.get("number_of_children"), _("number of children"))
        raw_ages = str(data.get("children_ages") or "").strip()
        ages = [age.strip() for age in raw_ages.split(",")] if raw_ages else []
        if child_count < 0 or child_count > 50 or len(ages) != child_count or any(not age.isdigit() for age in ages):
            frappe.throw(_("Enter a whole-number age for each child, including 0 for children under 1 year."))

    doc = frappe.new_doc("Baseline Survey")
    doc.client_id = owner.name
    doc.cycle = 1 + frappe.db.count("Baseline Survey", {"client_id": owner.name})
    doc.review_status = "Awaiting Review"
    doc.submitted_via = "Counsellor"
    doc.consent = data["consent"]
    if data["consent"] == "Declined":
        doc.declined_reason = _long(data.get("declined_reason"), _("The reason"))
    else:
        for key in BASELINE_SHORT:
            if key in data:
                value = data[key]
                if key == "coping_behaviour" and isinstance(value, list):
                    value = ", ".join(str(item) for item in value)
                doc.set(key, _short(value, key.replace("_", " ")))
        for key in BASELINE_LONG:
            if key in data:
                doc.set(key, _long(data[key], key.replace("_", " ")))
        if "dependants" in data:
            doc.dependants = _int(data["dependants"], _("dependants"))
        if data.get("has_children") == "Yes":
            child_count = _int(data.get("number_of_children"), _("number of children"))
            doc.number_of_children = child_count
        for key in BASELINE_CHECKS:
            if key in data:
                doc.set(key, 1 if data[key] else 0)
        doc.status = "Completed"
    doc.insert()
    from krcti_mhpss.permissions import write_audit_log
    write_audit_log("Baseline submitted", owner.name, "Baseline workflow", details=f"cycle={doc.cycle}; via=Counsellor")
    return {"name": doc.name}


# ------------------------------------------------------- appointments


def _appointment(name):
    if not name or not frappe.db.exists("Appointment", name):
        frappe.throw(_("Appointment not found."), frappe.DoesNotExistError)
    doc = frappe.get_doc("Appointment", name)
    if not doc.has_permission("read"):
        frappe.throw(_("Appointment not found."), frappe.DoesNotExistError)
    return doc


@frappe.whitelist()
def appointment_detail(name=None):
    require_roles(COUNSELLOR, ADMIN_ROLE)
    doc = _appointment(name)
    result = {field: doc.get(field) for field in APPOINTMENT_DETAIL}
    result["referral_history"] = _referral_rows(doc.name)
    return result


@frappe.whitelist()
def session_record_detail(name=None):
    require_roles(COUNSELLOR, ADMIN_ROLE)
    doc = _appointment(name)
    client = _client_for_user(doc.client_id)
    appointment = {field: doc.get(field) for field in APPOINTMENT_DETAIL}
    appointment["referral_history"] = _referral_rows(doc.name)
    appointment["overdue"] = _flag([appointment])[0]["overdue"]
    history = frappe.get_list(
        "Appointment", filters={"client_id": client.name}, fields=list(APPOINTMENT_DETAIL),
        order_by="date_time asc", limit=0,
    )
    for row in history:
        row["referral_history"] = _referral_rows(row.name)
    return {
        "appointment": appointment,
        "case_status": client.case_status,
        "can_manage": doc.counsellor_id == frappe.session.user or is_admin(),
        "history": _flag(history),
    }


@frappe.whitelist(methods=["POST"])
def record_session(name=None, data=None):
    """Save the clinical session record and complete its scheduled appointment atomically."""
    require_roles(COUNSELLOR)
    doc = _appointment(name)
    if doc.counsellor_id != frappe.session.user and not is_admin():
        frappe.throw(_("Only the counsellor assigned to this appointment can record the session."), frappe.PermissionError)
    if doc.status != "Scheduled":
        frappe.throw(_("Only a scheduled appointment can be recorded."))
    client = _client_for_user(doc.client_id)
    if client.case_status == "Closed":
        frappe.throw(_("Closed cases are read-only."))
    data = _data(data)
    if doc.session_type == "Group Session":
        _only(data, ("session_details", "pss_adequately_addressed"))
        if not doc.group_session_id:
            frappe.throw(_("This group session is missing its participant link. Contact support."))
        members = frappe.get_all(
            "Appointment",
            filters={"group_session_id": doc.group_session_id},
            fields=["name", "client_id", "counsellor_id", "date_time", "status"],
            order_by="client_id asc",
            limit=0,
        )
        if len(members) < 2 or any(member.counsellor_id != frappe.session.user for member in members):
            frappe.throw(_("This group session is not assigned to you or is missing participants."), frappe.PermissionError)
        if any(member.status != "Scheduled" for member in members):
            frappe.throw(_("Every appointment in this group must still be scheduled before you can record the session."))
        if any(get_datetime(member.date_time) > now_datetime() for member in members):
            frappe.throw(_("A group session in the future cannot be recorded."))
        participants = []
        for member in members:
            client_row = frappe.db.get_value("Client", member.client_id, ["scholar_code", "case_status"], as_dict=True)
            if not client_row or client_row.case_status == "Closed":
                frappe.throw(_("A closed or missing client case cannot be included in this group session."))
            participants.append(client_row.scholar_code or member.client_id)
        header = f"Group session completed with {len(members)} participants ({', '.join(participants)}).\n\nSession details:\n"
        details = _long(data.get("session_details"), _("Session details"), max(1, 4000 - len(header)))
        if not details:
            frappe.throw(_("Complete the session details field before saving the group session."))
        answer = data.get("pss_adequately_addressed")
        if answer not in ("Yes", "No"):
            frappe.throw(_("Choose Yes or No for whether the PSS session addressed the identified concerns."))
        shared_details = header + details
        for member in members:
            appointment = frappe.get_doc("Appointment", member.name)
            appointment.session_details = shared_details
            appointment.pss_adequately_addressed = answer
            appointment.status = "Completed"
            appointment.overdue_notification_read = 0
            appointment.save()
            notify_programme_managers(appointment, "Session completed")
        return {"name": doc.name, "status": "Completed", "group_session_id": doc.group_session_id, "participants": len(members)}
    allowed = SESSION_RECORD_TEXT
    _only(data, allowed + ("urgency_level", "mode_of_contact") + tuple(FOLLOWUP_SELECT_FIELDS) + tuple(FOLLOWUP_YN_FIELDS) + tuple(SESSION_YN_FIELDS))
    required = (
        ("session_details", "risk_assessment", "followup_takeaways")
        if doc.session_type == "Follow-Up"
        else tuple(key for key in SESSION_RECORD_REQUIRED if key != "follow_up_plan")
        if doc.session_type == "Termination"
        else tuple(key for key in SESSION_RECORD_REQUIRED if key not in ("follow_up_plan", "presenting_issues"))
    )
    for key in required:
        if not _long(data.get(key), _(key.replace("_", " ")), 4000):
            frappe.throw(_("Complete the {0} field before saving the session.").format(key.replace("_", " ")))
    urgency = data.get("urgency_level")
    if urgency not in SESSION_URGENCY_LEVELS:
        frappe.throw(_("Choose an urgency level."))
    if data.get("pss_adequately_addressed") not in ("Yes", "No"):
        frappe.throw(_("Choose Yes or No for whether the PSS session addressed the identified concerns."))
    if doc.session_type == "First Session" and data.get("mode_of_contact") not in ("Tele counselling Session", "Physical Session"):
        frappe.throw(_("Choose Tele counselling Session or Physical Session as the mode of counselling."))
    if doc.session_type == "Follow-Up":
        if data.get("mode_of_contact") not in ("Physical Individual", "Tele-counselling"):
            frappe.throw(_("Choose Physical Individual or Tele-counselling as the mode of counseling."))
        for key, options in FOLLOWUP_SELECT_FIELDS.items():
            if data.get(key) not in options:
                frappe.throw(_("Choose a valid {0} for the follow-up session.").format(_(key.replace("_", " "))))
        for key, options in FOLLOWUP_YN_FIELDS.items():
            if data.get(key) not in options:
                frappe.throw(_("Choose Yes or No for {0}.").format(_(key.replace("_", " "))))
        for answer_field, detail_field, label in (
            ("followup_new_issues_present", "followup_new_issues", _("new issues or stressors")),
            ("followup_evident_changes_present", "followup_evident_changes", _("evident changes")),
        ):
            if data[answer_field] == "Yes" and not _long(data.get(detail_field), _(detail_field.replace("_", " ")), 4000):
                frappe.throw(_("Describe the {0} selected as Yes.").format(label))
            if data[answer_field] == "No":
                data[detail_field] = ""
        if data["followup_new_presenting_issues"] == "Yes":
            if not _issue_list(data.get("presenting_issues")):
                frappe.throw(_("Select at least one new presenting issue."))
            data["presenting_issues"] = _issue_list(data.get("presenting_issues"))
        else:
            data["presenting_issues"] = ""
    else:
        data["presenting_issues"] = _issue_list(data.get("presenting_issues"))
        if not data["presenting_issues"]:
            frappe.throw(_("Select at least one presenting issue."))
    issue_values = frappe.parse_json(data["presenting_issues"]) if data.get("presenting_issues") else []
    if "Other Presenting Issues" in issue_values:
        if not _long(data.get("other_presenting_issue"), _("Other presenting issue"), 4000):
            frappe.throw(_("Describe the other presenting issue."))
    else:
        data["other_presenting_issue"] = ""
    data["linkages"] = _choice_list(data.get("linkages"), SESSION_LINKAGES, _("linkages"))
    linkage_values = frappe.parse_json(data["linkages"]) if data.get("linkages") else []
    if linkage_values and not _long(data.get("linkage_description"), _("Linkage description"), 4000):
        frappe.throw(_("Describe the linkage selected."))
    if "Other" in linkage_values and not _long(data.get("linkage_other"), _("Other linkage"), 500):
        frappe.throw(_("Specify the other linkage."))
    if "Other" not in linkage_values:
        data["linkage_other"] = ""
    if doc.session_type != "Termination":
        if data.get("needs_follow_up") not in ("Yes", "No"):
            frappe.throw(_("Choose whether the client needs follow-up."))
        if data["needs_follow_up"] == "Yes" and not _long(data.get("follow_up_plan"), _("Follow-up plan"), 4000):
            frappe.throw(_("Complete the follow-up plan when follow-up is required."))
        if data["needs_follow_up"] == "Yes" and not data.get("next_follow_up_date"):
            frappe.throw(_("Enter the next follow-up date when follow-up is required."))
        if data["needs_follow_up"] == "No":
            data["follow_up_plan"] = ""
            data["next_follow_up_date"] = None
        elif data.get("next_follow_up_date"):
            try:
                next_follow_up_date = frappe.utils.getdate(data["next_follow_up_date"])
            except Exception:
                frappe.throw(_("Enter a valid next follow-up date."))
            if next_follow_up_date < frappe.utils.getdate(doc.date_time):
                frappe.throw(_("The next follow-up date cannot be before this session."))
            data["next_follow_up_date"] = next_follow_up_date
    for key in SESSION_RECORD_TEXT:
        doc.set(key, _long(data.get(key), _(key.replace("_", " ")), 4000))
    doc.pss_adequately_addressed = data["pss_adequately_addressed"]
    if doc.session_type in ("First Session", "Follow-Up"):
        doc.mode_of_contact = data["mode_of_contact"]
    if doc.session_type == "Follow-Up":
        for key in FOLLOWUP_YN_FIELDS:
            doc.set(key, data[key])
        for key in FOLLOWUP_SELECT_FIELDS:
            doc.set(key, data[key])
    if doc.session_type != "Termination":
        doc.needs_follow_up = data["needs_follow_up"]
    doc.urgency_level = urgency
    # Clear any dismissal when this overdue follow-up is completed. Completed
    # appointments no longer qualify for the overdue-notification query.
    doc.overdue_notification_read = 0
    doc.status = "Completed"
    doc.save()
    notify_programme_managers(doc, "Session completed")
    if doc.session_type == "Termination" or doc.needs_follow_up == "No":
        # Ending a case closes the full thread. Cancel any appointments that
        # were booked before termination so none remain actionable afterward.
        pending = frappe.get_all(
            "Appointment",
            filters={"client_id": doc.client_id, "status": "Scheduled", "name": ["!=", doc.name]},
            pluck="name",
        )
        for appointment_name in pending:
            appointment = frappe.get_doc("Appointment", appointment_name)
            appointment.status = "Cancelled"
            frappe.flags.allow_session_closure = True
            appointment.save()
            frappe.flags.allow_session_closure = False
        client.case_status = "Closed"
        frappe.flags.close_case_without_termination = doc.session_type != "Termination"
        client.save()
        frappe.flags.close_case_without_termination = False
    return {"name": doc.name, "status": doc.status}


@frappe.whitelist(methods=["POST"])
def save_appointment(name=None, client=None, data=None):
    """Book an appointment, or change a scheduled one. The counsellor and status are never taken from the request."""
    require_roles(COUNSELLOR)
    data = _data(data)
    _only(data, APPOINTMENT_FIELDS)
    if data.get("session_type") == "Group Session" and not name:
        frappe.throw(_("Use group booking to include multiple clients in a group session."))

    is_new = not name
    if name:
        doc = _appointment(name)
        if doc.status != "Scheduled":
            frappe.throw(_("Only a scheduled appointment can be edited."))
        if doc.group_session_id:
            frappe.throw(_("Group appointments must be changed from the group booking."))
    else:
        owner = _client_for_user(client)
        doc = frappe.new_doc("Appointment")
        doc.client_id = owner.name
        doc.counsellor_id = frappe.session.user if is_counsellor() else owner.assigned_counsellor

    if "date_time" in data or not name:
        doc.date_time = _when(data.get("date_time"))
        doc.overdue_notification_read = 0
        doc.overdue_notification_emailed = 0
    if "duration_minutes" in data:
        doc.duration_minutes = _int(data["duration_minutes"], _("the duration"))
    for key in ("session_type", "mode_of_contact"):
        if key in data:
            doc.set(key, _short(data[key], key.replace("_", " "), 40))
            if key == "session_type":
                doc.overdue_notification_read = 0
                doc.overdue_notification_emailed = 0
    if "location" in data:
        doc.location = _short(data["location"], _("The location"))
    if "notes" in data:
        doc.notes = _long(data["notes"], _("The notes"), 1000)

    doc.save() if name else doc.insert()
    if is_new and is_counsellor():
        notify_programme_managers(doc, "Appointment booked")
    return {"name": doc.name}


@frappe.whitelist(methods=["POST"])
def save_group_appointment(clients=None, data=None):
    """Book one group session against each assigned client so every case history gets its own entry."""
    require_roles(COUNSELLOR)
    client_names = frappe.parse_json(clients) if isinstance(clients, str) else clients
    if not isinstance(client_names, list):
        frappe.throw(_("Choose the clients for this group session."))
    client_names = list(dict.fromkeys(str(name).strip() for name in client_names if str(name).strip()))
    if len(client_names) < 2:
        frappe.throw(_("A group session needs at least two clients."))
    if len(client_names) > 50:
        frappe.throw(_("A group session can include up to 50 clients."))
    data = _data(data)
    _only(data, APPOINTMENT_FIELDS)
    if data.get("session_type") != "Group Session":
        frappe.throw(_("Choose Group Session as the session type."))
    when = _when(data.get("date_time"))
    duration = _int(data.get("duration_minutes", 60), _("the duration"))
    mode = _short(data.get("mode_of_contact"), _("Mode of contact"), 40)
    if not when or not mode:
        frappe.throw(_("Choose a date, time and mode of contact."))
    group_id = frappe.generate_hash(length=16)
    created = []
    for client_name in client_names:
        owner = _client_for_user(client_name)
        if owner.assigned_counsellor != frappe.session.user:
            frappe.throw(_("You can only include clients assigned to you."), frappe.PermissionError)
        if owner.case_status == "Closed":
            frappe.throw(_("Closed cases cannot be included in a group session."))
        appointment = frappe.new_doc("Appointment")
        appointment.update({
            "client_id": owner.name,
            "counsellor_id": frappe.session.user,
            "date_time": when,
            "duration_minutes": duration,
            "session_type": "Group Session",
            "group_session_id": group_id,
            "mode_of_contact": mode,
            "location": _short(data.get("location"), _("The location")) if data.get("location") else "",
            "notes": _long(data.get("notes"), _("The notes"), 1000),
            "overdue_notification_read": 0,
            "overdue_notification_emailed": 0,
        })
        appointment.insert()
        created.append(appointment)
    for appointment in created:
        notify_programme_managers(appointment, "Appointment booked")
    return {"group_session_id": group_id, "appointments": [appointment.name for appointment in created]}


@frappe.whitelist()
def referral_counsellors():
    require_roles(COUNSELLOR)
    users = frappe.get_all("User", filters={"enabled": 1, "user_type": "System User"}, fields=["name", "full_name"], order_by="full_name asc")
    return [
        {"name": row.name, "full_name": row.full_name or row.name}
        for row in users
        if row.name != frappe.session.user and COUNSELLOR in frappe.get_roles(row.name)
    ]


@frappe.whitelist(methods=["POST"])
def refer_appointment(name=None, to_counsellor=None, reason=None):
    require_roles(COUNSELLOR)
    doc = _appointment(name)
    if doc.status != "Scheduled":
        frappe.throw(_("Only a scheduled appointment can be referred."))
    if doc.counsellor_id != frappe.session.user:
        frappe.throw(_("Only the counsellor currently responsible for this appointment can refer it."), frappe.PermissionError)
    if not to_counsellor or to_counsellor == frappe.session.user:
        frappe.throw(_("Choose a different counsellor to receive this appointment."))
    if not frappe.db.get_value("User", to_counsellor, "enabled") or COUNSELLOR not in frappe.get_roles(to_counsellor):
        frappe.throw(_("Choose an active MHPSS counsellor."))
    client = _client_for_user(doc.client_id)
    if client.case_status == "Closed":
        frappe.throw(_("Closed cases cannot be referred."))
    reason = _long(reason, _("The referral reason"), 2000)
    if not reason:
        frappe.throw(_("Enter a reason for this referral."))

    doc.append("referral_history", {
        "from_counsellor": frappe.session.user,
        "to_counsellor": to_counsellor,
        "reason": reason,
        "referred_on": now_datetime(),
    })
    doc.counsellor_id = to_counsellor
    frappe.flags.allow_appointment_referral = True
    try:
        doc.flags.ignore_permissions = True
        doc.save()
    finally:
        frappe.flags.allow_appointment_referral = False
    _email_referral_notification(frappe.session.user, to_counsellor, doc.name)
    return {"name": doc.name, "counsellor_id": doc.counsellor_id}


def _email_referral_notification(from_counsellor, to_counsellor, appointment_name):
    """Queue a brief email for both counsellors without exposing client details."""
    appointment_url = get_url("/frontend")
    for user, subject, message in (
        (to_counsellor, _("An appointment has been referred to you"), _("Appointment {0} has been referred to you. Sign in to the MHPSS case management system to review it: {1}").format(appointment_name, appointment_url)),
        (from_counsellor, _("Your appointment referral was recorded"), _("Your referral for appointment {0} was recorded. View the case in the MHPSS case management system: {1}").format(appointment_name, appointment_url)),
    ):
        email = frappe.db.get_value("User", user, "email")
        if not email:
            continue
        try:
            frappe.sendmail(recipients=email, subject=subject, message=message)
        except Exception:
            frappe.log_error(frappe.get_traceback(), _("Could not email an appointment referral notification"))


@frappe.whitelist()
def referral_notifications():
    require_roles(COUNSELLOR)
    user = frappe.session.user
    rows = frappe.get_all(
        "Appointment Referral",
        or_filters={"from_counsellor": user, "to_counsellor": user},
        fields=["name", "parent", "from_counsellor", "to_counsellor", "reason", "referred_on", "source_seen", "target_seen"],
        order_by="referred_on desc",
        limit=20,
    )
    result = []
    for row in rows:
        appt = frappe.db.get_value("Appointment", row.parent, ["client_id", "client_name", "date_time"], as_dict=True)
        if not appt:
            continue
        client = frappe.db.get_value("Client", appt.client_id, ["scholar_code"], as_dict=True)
        result.append({
            "id": row.name,
            "appointment": row.parent,
            "client_id": appt.client_id,
            "client_name": appt.client_name,
            "scholar_code": client.scholar_code if client else "",
            "date_time": appt.date_time,
            "from_counsellor": row.from_counsellor,
            "from_name": frappe.db.get_value("User", row.from_counsellor, "full_name") or row.from_counsellor,
            "to_counsellor": row.to_counsellor,
            "to_name": frappe.db.get_value("User", row.to_counsellor, "full_name") or row.to_counsellor,
            "reason": row.reason,
            "referred_on": row.referred_on,
            "direction": "sent" if row.from_counsellor == user else "received",
        })
    result = [
        item for item in result
        if not (item["direction"] == "sent" and frappe.db.get_value("Appointment Referral", item["id"], "source_seen"))
        and not (item["direction"] == "received" and frappe.db.get_value("Appointment Referral", item["id"], "target_seen"))
    ]
    return {"notifications": result, "unread_count": len(result)}


@frappe.whitelist(methods=["POST"])
def mark_referral_notifications_read(name=None):
    require_roles(COUNSELLOR)
    user = frappe.session.user
    if name:
        row = frappe.db.get_value(
            "Appointment Referral", name,
            ["from_counsellor", "to_counsellor", "source_seen", "target_seen"],
            as_dict=True,
        )
        if not row or user not in (row.from_counsellor, row.to_counsellor):
            frappe.throw(_("Referral notification not found."), frappe.PermissionError)
        field = "source_seen" if row.from_counsellor == user else "target_seen"
        frappe.db.set_value("Appointment Referral", name, field, 1, update_modified=False)
        return {"ok": True}

    for field, party_field in (("source_seen", "from_counsellor"), ("target_seen", "to_counsellor")):
        names = frappe.get_all("Appointment Referral", filters={party_field: user, field: 0}, pluck="name", limit=0)
        for name in names:
            frappe.db.set_value("Appointment Referral", name, field, 1, update_modified=False)
    return {"ok": True}


@frappe.whitelist(methods=["POST"])
def set_appointment_status(name=None, status=None):
    require_roles(KRCTI_PM, WOC_PM)
    if status == "Completed":
        frappe.throw(_("Use In-session to complete the session record."))
    if status != "Cancelled":
        frappe.throw(_("An appointment can only be cancelled here."))
    doc = _appointment(name)
    if doc.status != "Scheduled":
        frappe.throw(_("Only a scheduled appointment can be cancelled."))
    frappe.throw(_("Use Programme session management to cancel an appointment and record the reason."))
