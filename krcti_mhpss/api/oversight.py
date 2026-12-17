import json
import re

import frappe
from frappe import _
from frappe.query_builder.functions import Count
from frappe.utils import add_days, cint, getdate, now_datetime, nowdate
from frappe.utils.password import check_password

from krcti_mhpss.utils import ADMIN_ROLE, ADMIN_ROLES, COUNSELLOR, KRCTI_PM, MODES, WOC_PM, calculate_age, get_active_cohort, require_roles, roles_of


WOC_STREAMS = ("Scholarship/Education", "Enterprise Development", "Workforce Development")
PM_NOTIFICATION_APP = "krcti_mhpss"
PM_NOTIFICATION_TITLES = ("Appointment booked", "Session completed")


def _cohort_settings_payload():
    active = get_active_cohort()
    cohorts = []
    for number in range(1, 10):
        count = frappe.db.count("Client", {"cohort": str(number)})
        cohorts.append({"cohort": str(number), "count": count, "remaining": max(0, 99 - count), "full": count >= 99})
    return {"active_cohort": active, "cohorts": cohorts}


@frappe.whitelist()
def programme_cohort_settings():
    require_roles(KRCTI_PM, WOC_PM)
    return _cohort_settings_payload()


@frappe.whitelist(methods=["POST"])
def set_active_cohort(cohort=None, password=None):
    require_roles(KRCTI_PM, WOC_PM)
    if not password:
        frappe.throw(_("Enter your password to confirm the cohort change."), frappe.ValidationError)
    try:
        check_password(frappe.session.user, password)
    except frappe.AuthenticationError:
        frappe.throw(_("The password is incorrect. Cohort was not changed."), frappe.AuthenticationError)
    cohort = str(cohort or "").strip()
    if cohort not in {str(number) for number in range(1, 10)}:
        frappe.throw(_("Choose a cohort from 1 to 9."))
    current = get_active_cohort()
    if cohort == current:
        return _cohort_settings_payload()
    next_cohort = str(int(current) + 1)
    if int(current) >= 9 or cohort != next_cohort:
        next_label = next_cohort if int(current) < 9 else _("none; all cohorts are active")
        frappe.throw(_("Cohorts must be activated in order. The next cohort available is {0}; earlier cohorts cannot be reactivated and later cohorts cannot be skipped.").format(next_label))
    if frappe.db.count("Client", {"cohort": cohort}) >= 99:
        frappe.throw(_("Cohort {0} already has 99 clients. Choose a cohort with available places.").format(cohort))
    settings = frappe.get_single("MHPSS Programme Settings")
    settings.active_cohort = cohort
    settings.save(ignore_permissions=True)
    return _cohort_settings_payload()


def _range(date_from, date_to):
    end = getdate(date_to or nowdate())
    start = getdate(date_from or add_days(end, -30))
    if start > end or (end - start).days > 400:
        frappe.throw(_("Choose a date range of up to 400 days."))
    return start, end


def _scope():
    roles = roles_of()
    if WOC_PM in roles and not ({KRCTI_PM, *ADMIN_ROLES} & roles):
        return "WoC"
    return "KRCTI" if KRCTI_PM in roles else "Admin"


def _conditions(table, scope, client_field="client_id"):
    if scope != "WoC":
        return []
    Client = frappe.qb.DocType("Client")
    client_names = frappe.qb.from_(Client).select(Client.name).where(Client.programme_stream.isin(WOC_STREAMS))
    return [getattr(table, client_field).isin(client_names)]


def _programme_client(name):
    client = frappe.db.get_value("Client", name, ["name", "programme_stream"], as_dict=True)
    if not client or (_scope() == "WoC" and client.programme_stream not in WOC_STREAMS):
        frappe.throw(_("Client not found in your programme."), frappe.PermissionError)
    return client


def _counsellor_names():
    # Programme managers in either programme can oversee every counsellor.
    # Client and appointment data remain programme-scoped by their own queries.
    return set(frappe.get_all("Has Role", filters={"role": COUNSELLOR, "parenttype": "User"}, pluck="parent", limit=0))


def _programme_counsellor(user):
    if user not in _counsellor_names():
        frappe.throw(_("Counsellor not found in your programme."), frappe.PermissionError)
    return user


def _activity_scope_log(row, scope):
    if scope != "WoC":
        return True
    if row.module == "Authentication":
        return row.actor in _counsellor_names()
    if row.module in ("User management", "Role management"):
        return row.affected_record in _counsellor_names()
    record = row.affected_record
    if not record:
        return False
    if frappe.db.exists("Appointment", record):
        client_name = frappe.db.get_value("Appointment", record, "client_id")
    elif frappe.db.exists("Client", record):
        client_name = record
    else:
        return False
    return bool(client_name and frappe.db.get_value("Client", client_name, "programme_stream") in WOC_STREAMS)


@frappe.whitelist()
def programme_clients(search=None, status=None, cohort=None, counsellor=None, start=0, page_length=50):
    require_roles(KRCTI_PM, WOC_PM)
    start, page_length = max(0, cint(start)), max(1, min(cint(page_length) or 50, 100))
    filters = {}
    if _scope() == "WoC":
        filters["programme_stream"] = ["in", WOC_STREAMS]
    cohort = str(cohort or "").strip()
    if cohort:
        if cohort not in {str(number) for number in range(1, 10)}:
            frappe.throw(_("Choose a cohort from 1 to 9."))
        filters["cohort"] = cohort
    counsellor = str(counsellor or "").strip()
    if counsellor == "unassigned":
        filters["assigned_counsellor"] = ["is", "not set"]
    elif counsellor:
        if counsellor not in _counsellor_names():
            frappe.throw(_("Choose a counsellor in your programme."), frappe.PermissionError)
        filters["assigned_counsellor"] = counsellor
    status = str(status or "").strip()
    if status == "Active":
        filters["case_status"] = ["!=", "Closed"]
    elif status == "Closed":
        filters["case_status"] = "Closed"
    elif status:
        frappe.throw(_("Choose Active or Closed client status."))
    search = " ".join(str(search or "").split())[:80]
    or_filters = None
    if search:
        like = f"%{search}%"
        or_filters = [["Client", "scholar_code", "like", like], ["Client", "full_name", "like", like], ["Client", "phone_number", "like", like]]
        # Institution is a Link field; search its display label as well as
        # the stored link value so manager-side searches match what users see.
        institutions = frappe.get_all(
            "Institution",
            filters={"institution_name": ["like", like]},
            pluck="name",
            limit=0,
        )
        if institutions:
            or_filters.append(["Client", "institution", "in", institutions])
    total = frappe.db.count("Client", filters=filters)
    rows = frappe.get_all("Client", filters=filters, or_filters=or_filters,
        fields=["name", "full_name", "scholar_code", "phone_number", "programme_stream", "case_status", "assigned_counsellor", "institution", "course_programme", "study_programme", "study_program", "modified"],
        order_by="modified desc", start=start, page_length=page_length)
    names = _names({row.assigned_counsellor for row in rows if row.assigned_counsellor})
    client_names = [row.name for row in rows]
    latest_baselines = {}
    if client_names:
        session_counts = frappe.db.sql(
            """select client_id, count(*) as sessions
               from `tabAppointment`
               where client_id in %(client_names)s
               group by client_id""",
            {"client_names": tuple(client_names)},
            as_dict=True,
        )
        counts_by_client = {row.client_id: row.sessions for row in session_counts}
        surveys = frappe.get_all("Baseline Survey", filters={"client_id": ["in", client_names]}, fields=["name", "client_id", "cycle", "review_status"], order_by="cycle desc, creation desc", limit=0)
        for survey in surveys:
            latest_baselines.setdefault(survey.client_id, survey)
    for row in rows:
        row["counsellor_name"] = names.get(row.assigned_counsellor, "Unassigned")
        row["sessions"] = counts_by_client.get(row.name, 0) if client_names else 0
        baseline = latest_baselines.get(row.name)
        row["baseline_review_status"] = baseline.review_status if baseline else "Not started"
        # Follow-Up Pending remains an internal workflow value; the programme list
        # presents the requested two-state status of Active or Closed.
        row["case_status"] = "Closed" if row.case_status == "Closed" else "Active"
    if search:
        total = len(frappe.get_all("Client", filters=filters, or_filters=or_filters, pluck="name", limit=0))
    return {"clients": rows, "total": total}


@frappe.whitelist()
def programme_client_detail(name=None):
    require_roles(KRCTI_PM, WOC_PM)
    _programme_client(name)
    client = frappe.get_doc("Client", name).as_dict()
    client["age"] = calculate_age(client.get("date_of_birth")) if client.get("date_of_birth") else client.get("age")
    client["programme_case_status"] = "Closed" if client.get("case_status") == "Closed" else "Active"
    client["assigned_counsellor_name"] = _names({client.get("assigned_counsellor")}).get(client.get("assigned_counsellor"), "")
    survey_names = frappe.get_all("Baseline Survey", filters={"client_id": name}, fields=["name", "cycle"], order_by="cycle desc, creation desc", limit=0)
    client["baseline_surveys"] = []
    for row in survey_names:
        survey = frappe.get_doc("Baseline Survey", row.name).as_dict()
        survey.pop("token_hash", None)
        survey.pop("token_expires_on", None)
        survey.pop("domestic_situation", None)
        client["baseline_surveys"].append(survey)
    client["baseline_survey"] = client["baseline_surveys"][0] if client["baseline_surveys"] else None
    appointments = frappe.get_all("Appointment", filters={"client_id": name}, fields=[
        "name", "scholar_code", "counsellor_id", "counsellor_name", "date_time", "modified", "duration_minutes", "session_type", "mode_of_contact", "status",
        "session_details", "pss_adequately_addressed", "participant_challenges", "counsellor_challenges", "presenting_issues", "other_presenting_issue", "issue_subclassifications", "interventions_applied", "linkages", "linkage_other", "linkage_description", "linkage_comments", "next_follow_up_date", "referrals_made", "urgency_level", "risk_assessment",
        "needs_follow_up", "follow_up_plan", "followup_wellbeing_rating", "followup_stress_frequency", "followup_new_presenting_issues",
        "followup_new_issues_present", "followup_new_issues", "followup_evident_changes_present", "followup_evident_changes",
        "followup_goals_discussed", "progress_previous_goals", "followup_challenges", "followup_coping_support", "followup_support_effectiveness",
        "followup_additional_support", "followup_mood_affect", "followup_mood_other", "followup_engagement_level", "followup_risk_concerns", "counsellor_observations", "followup_recommendations",
        "followup_takeaways", "next_session_focus", "followup_action", "audio_recording"], order_by="date_time asc", limit=0)
    names = _names({row.counsellor_id for row in appointments if row.counsellor_id})
    appointment_names = [row.name for row in appointments]
    actions = frappe.get_all("Appointment Management Event", filters={"parent": ["in", appointment_names]} if appointment_names else {"parent": ""},
        fields=["parent", "event_type", "from_counsellor", "to_counsellor", "manager", "reason", "event_time"], order_by="event_time asc", limit=0)
    action_users = _names({user for row in actions for user in (row.from_counsellor, row.to_counsellor, row.manager) if user})
    actions_by_parent = {}
    for action in actions:
        action["from_name"] = action_users.get(action.from_counsellor, action.from_counsellor)
        action["to_name"] = action_users.get(action.to_counsellor, action.to_counsellor)
        action["manager_name"] = action_users.get(action.manager, action.manager)
        actions_by_parent.setdefault(action.parent, []).append(action)
    for row in appointments:
        row["counsellor_name"] = names.get(row.counsellor_id, row.counsellor_name or row.counsellor_id)
        row["overdue"] = row.status == "Scheduled" and row.date_time < now_datetime()
        row["management_history"] = actions_by_parent.get(row.name, [])
    referral_rows = frappe.get_all("Appointment Referral", filters={"parent": ["in", appointment_names], "parenttype": "Appointment", "parentfield": "referral_history"} if appointment_names else {"parent": ""},
        fields=["parent", "from_counsellor", "to_counsellor", "reason", "referred_on"], order_by="idx asc", limit=0)
    referral_users = _names({user for row in referral_rows for user in (row.from_counsellor, row.to_counsellor) if user})
    referrals_by_parent = {}
    for referral in referral_rows:
        referral["from_name"] = referral_users.get(referral.from_counsellor, referral.from_counsellor)
        referral["to_name"] = referral_users.get(referral.to_counsellor, referral.to_counsellor)
        referrals_by_parent.setdefault(referral.parent, []).append(referral)
    for row in appointments:
        row["referral_history"] = referrals_by_parent.get(row.name, [])
    client["case_history"] = appointments
    return client


@frappe.whitelist()
def programme_counsellors():
    require_roles(KRCTI_PM, WOC_PM)
    names = _counsellor_names()
    rows = frappe.get_all("User", filters={"name": ["in", sorted(names)]},
        fields=["name", "full_name", "enabled", "last_login", "creation", "krcti_programme_scope"],
        order_by="full_name asc", limit=0) if names else []
    if not rows:
        return []
    client_filters = {
        "assigned_counsellor": ["in", [row.name for row in rows]],
        "case_status": ["!=", "Closed"],
    }
    if _scope() == "WoC":
        client_filters["programme_stream"] = ["in", WOC_STREAMS]
    caseloads = {}
    for client in frappe.get_all("Client", filters=client_filters, fields=["assigned_counsellor"], limit=0):
        caseloads[client.assigned_counsellor] = caseloads.get(client.assigned_counsellor, 0) + 1
    for row in rows:
        row["active_caseload"] = caseloads.get(row.name, 0)
    return rows


@frappe.whitelist(methods=["POST"])
def programme_save_counsellor(email=None, first_name=None, last_name=None, password=None, user=None, action="create"):
    require_roles(KRCTI_PM, WOC_PM)
    scope = _scope()
    if action == "create":
        email = " ".join(str(email or "").split()).lower()
        first_name = " ".join(str(first_name or "").split())
        if not email or "@" not in email or not first_name or len(str(password or "")) < 8:
            frappe.throw(_("Enter a valid email, first name and password of at least 8 characters."))
        if frappe.db.exists("User", email):
            frappe.throw(_("A user with this email already exists."))
        doc = frappe.new_doc("User")
        doc.update({"email": email, "first_name": first_name, "last_name": " ".join(str(last_name or "").split()),
                    "user_type": "System User", "enabled": 1, "send_welcome_email": 0,
                    "new_password": password, "krcti_programme_scope": scope})
        doc.set("roles", [])
        doc.append("roles", {"role": COUNSELLOR})
        doc.insert(ignore_permissions=True)
        return {"user": doc.name, "action": "created"}
    _programme_counsellor(user)
    if action not in ("deactivate", "remove"):
        frappe.throw(_("Choose create, deactivate or remove."))
    doc = frappe.get_doc("User", user)
    doc.enabled = 0
    doc.save(ignore_permissions=True)
    # Remove means retire the login while retaining links and historical attribution.
    return {"user": user, "action": "deactivated"}


@frappe.whitelist()
def programme_sessions(counsellor=None):
    require_roles(KRCTI_PM, WOC_PM)
    filters = {}
    if counsellor:
        _programme_counsellor(counsellor)
        filters["counsellor_id"] = counsellor
    if _scope() == "WoC":
        client_names = frappe.get_all("Client", filters={"programme_stream": ["in", WOC_STREAMS]}, pluck="name", limit=0)
        if not client_names:
            return []
        filters["client_id"] = ["in", client_names]
    rows = frappe.get_all("Appointment", filters=filters, fields=["name", "client_id", "client_name", "scholar_code", "counsellor_id", "counsellor_name", "date_time", "modified", "session_type", "mode_of_contact", "status"], order_by="date_time desc", limit=0)
    now = now_datetime()
    for row in rows:
        row["counsellor_name"] = frappe.db.get_value("User", row.counsellor_id, "full_name") or row.counsellor_id
        row["overdue"] = row.status == "Scheduled" and row.date_time < now
    return rows


@frappe.whitelist()
def programme_session_detail(name=None):
    require_roles(KRCTI_PM, WOC_PM)
    if not name:
        frappe.throw(_("Choose a session to view."))
    appointment = frappe.get_doc("Appointment", name)
    _programme_client(appointment.client_id)
    if appointment.status != "Completed":
        frappe.throw(_("Only completed sessions have a session record to view."))
    fields = (
        "name", "client_name", "scholar_code", "counsellor_id", "counsellor_name", "date_time", "modified",
        "session_type", "mode_of_contact", "duration_minutes", "session_details", "pss_adequately_addressed", "participant_challenges", "counsellor_challenges", "presenting_issues",
        "other_presenting_issue", "issue_subclassifications", "interventions_applied", "linkages", "linkage_other", "linkage_description", "linkage_comments", "next_follow_up_date", "referrals_made", "urgency_level", "risk_assessment",
        "needs_follow_up", "follow_up_plan", "progress_previous_goals", "followup_goals_discussed",
        "followup_challenges", "followup_new_issues_present", "followup_new_issues", "followup_new_presenting_issues",
        "followup_evident_changes_present", "followup_evident_changes", "followup_wellbeing_rating",
        "followup_stress_frequency", "followup_coping_support", "followup_support_effectiveness",
        "followup_additional_support", "followup_mood_affect", "followup_mood_other", "followup_engagement_level",
        "followup_risk_concerns", "counsellor_observations", "followup_recommendations", "followup_takeaways",
        "next_session_focus", "followup_action", "audio_recording",
    )
    result = {field: appointment.get(field) for field in fields}
    referrals = frappe.get_all(
        "Appointment Referral",
        filters={"parent": appointment.name, "parenttype": "Appointment", "parentfield": "referral_history"},
        fields=["name", "from_counsellor", "to_counsellor", "reason", "referred_on"],
        order_by="idx asc",
    )
    users = _names({user for row in referrals for user in (row.from_counsellor, row.to_counsellor) if user})
    result["referral_history"] = [
        {**row, "from_name": users.get(row.from_counsellor, row.from_counsellor), "to_name": users.get(row.to_counsellor, row.to_counsellor)}
        for row in referrals
    ]
    return result


@frappe.whitelist(methods=["POST"])
def programme_manage_session(name=None, action=None, counsellor=None, reason=None):
    require_roles(KRCTI_PM, WOC_PM)
    appointment = frappe.get_doc("Appointment", name)
    _programme_client(appointment.client_id)
    if appointment.status != "Scheduled":
        frappe.throw(_("Only scheduled sessions can be changed."))
    members = [appointment]
    if appointment.group_session_id:
        members = [
            frappe.get_doc("Appointment", row.name)
            for row in frappe.get_all(
                "Appointment", filters={"group_session_id": appointment.group_session_id, "status": "Scheduled"},
                fields=["name"], order_by="client_id asc", limit=0,
            )
        ]
        for member in members:
            _programme_client(member.client_id)
    reason = " ".join(str(reason or "").split())
    if len(reason) < 3 or len(reason) > 2000:
        frappe.throw(_("Enter a reason of 3 to 2000 characters."))
    if action == "reassign":
        _programme_counsellor(counsellor)
        if not frappe.db.get_value("User", counsellor, "enabled"):
            frappe.throw(_("Choose an active counsellor."))
        if counsellor == appointment.counsellor_id:
            frappe.throw(_("Choose a different counsellor."))
        original = appointment.counsellor_id
        event_type = "Reassigned"
        for member in members:
            member.counsellor_id = counsellor
    elif action == "cancel":
        original = appointment.counsellor_id
        event_type = "Cancelled"
        for member in members:
            member.status = "Cancelled"
    else:
        frappe.throw(_("Choose reassign or cancel."))
    frappe.flags.allow_programme_session_management = True
    frappe.flags.programme_session_action = True
    try:
        for member in members:
            member.append("management_history", {
                "event_type": event_type, "from_counsellor": member.counsellor_id if action == "cancel" else original,
                "to_counsellor": counsellor if action == "reassign" else None,
                "manager": frappe.session.user, "reason": reason, "event_time": now_datetime(),
            })
            member.save(ignore_permissions=True)
    finally:
        frappe.flags.allow_programme_session_management = False
        frappe.flags.programme_session_action = False
    from krcti_mhpss.permissions import write_audit_log
    for member in members:
        write_audit_log("Appointment reassigned" if action == "reassign" else "Appointment cancelled", member.name, "Session management", details=reason)
    return {"name": appointment.name, "status": appointment.status if action == "cancel" else "Scheduled", "counsellor_id": counsellor if action == "reassign" else appointment.counsellor_id, "participants": len(members)}


@frappe.whitelist()
def programme_counsellor_activity(user=None, start=0, page_length=100):
    require_roles(KRCTI_PM, WOC_PM)
    counsellors = _counsellor_names()
    if user:
        _programme_counsellor(user)
        actor_filter = ["actor", "=", user]
        affected_filter = ["affected_record", "=", user]
    else:
        if not counsellors:
            return {"logs": [], "total": 0}
        actor_filter = ["actor", "in", sorted(counsellors)]
        affected_filter = ["affected_record", "in", sorted(counsellors)]
    start, page_length = max(0, cint(start)), max(1, min(cint(page_length) or 100, 200))
    allowed = {"User logged in", "User logged out", "User account created", "User account updated", "User account activated", "User account deactivated", "User role changed", "Client registered", "Client updated", "Appointment booked", "Appointment updated", "Session completed", "Appointment cancelled", "Appointment reassigned"}
    rows = frappe.get_all("KRCTI Audit Log", filters={"action": ["in", sorted(allowed)]}, or_filters=[actor_filter, affected_filter], fields=["name", "actor", "action", "affected_record", "module", "outcome", "details", "creation"], order_by="creation desc", limit=0)
    rows = [row for row in rows if row.action in allowed and _activity_scope_log(row, _scope())]
    actor_names = _names({row.actor for row in rows if row.actor})
    for row in rows:
        row["actor_name"] = actor_names.get(row.actor, row.actor)
    return {"logs": rows[start:start + page_length], "total": len(rows)}


def _group(table, column, *conditions):
    field = getattr(table, column)
    query = frappe.qb.from_(table).select(field, Count("*").as_("n")).groupby(field)
    for condition in conditions:
        query = query.where(condition)
    return {row[column] or "Unspecified": row["n"] for row in query.run(as_dict=True)}


def _names(users):
    rows = frappe.get_all("User", filters={"name": ["in", sorted(users)]}, fields=["name", "full_name"]) if users else []
    return {row.name: row.full_name for row in rows}


def notify_programme_managers(appointment, event):
    """Create personal Frappe notifications for PMs whose programme includes this client."""
    if event not in PM_NOTIFICATION_TITLES:
        return
    client = frappe.db.get_value(
        "Client", appointment.client_id, ["programme_stream", "scholar_code"], as_dict=True
    )
    if not client:
        return
    manager_roles = [KRCTI_PM]
    if client.programme_stream in WOC_STREAMS:
        manager_roles.append(WOC_PM)
    recipients = frappe.get_all(
        "Has Role", filters={"role": ["in", manager_roles], "parenttype": "User"}, pluck="parent",
        parent_doctype="User",
    )
    code = client.scholar_code or appointment.scholar_code or "Scholar code unavailable"
    when = str(appointment.date_time or now_datetime())
    description = f"{code} · {appointment.session_type} · {when}"
    for user in set(recipients):
        if not frappe.db.get_value("User", user, "enabled"):
            continue
        notification = frappe.new_doc("Notification Log")
        notification.update({
            "for_user": user,
            "from_user": frappe.session.user,
            "app": PM_NOTIFICATION_APP,
            "title": event,
            "subject": event,
            "description": description,
            "email_content": description,
            "document_type": "Appointment",
            "document_name": appointment.name,
        })
        notification.insert(ignore_permissions=True)


@frappe.whitelist()
def programme_notifications():
    """Unread appointment and session activity for the logged-in programme manager."""
    require_roles(KRCTI_PM, WOC_PM)
    rows = frappe.get_all(
        "Notification Log",
        filters={
            "for_user": frappe.session.user,
            "read": 0,
            "app": PM_NOTIFICATION_APP,
            "title": ["in", PM_NOTIFICATION_TITLES],
            "document_type": "Appointment",
        },
        fields=["name", "title", "description", "document_name", "creation"],
        order_by="creation desc",
        limit=100,
    )
    scope = _scope()
    if scope == "WoC":
        rows = [
            row for row in rows
            if frappe.db.get_value(
                "Appointment", row.document_name, ["client_id"], as_dict=True
            )
            and frappe.db.get_value(
                "Client", frappe.db.get_value("Appointment", row.document_name, "client_id"), "programme_stream"
            ) in WOC_STREAMS
        ]
    return {"notifications": rows, "unread_count": len(rows)}


@frappe.whitelist(methods=["POST"])
def mark_programme_notifications_read(name=None):
    """Mark one or all programme notifications read for the current manager."""
    require_roles(KRCTI_PM, WOC_PM)
    filters = {
        "for_user": frappe.session.user,
        "read": 0,
        "app": PM_NOTIFICATION_APP,
        "title": ["in", PM_NOTIFICATION_TITLES],
    }
    names = [name] if name else frappe.get_all("Notification Log", filters=filters, pluck="name")
    changed = 0
    for notification_name in names:
        log = frappe.db.get_value("Notification Log", notification_name, ["for_user", "app", "title", "read"], as_dict=True)
        if not log or log.for_user != frappe.session.user or log.app != PM_NOTIFICATION_APP or log.title not in PM_NOTIFICATION_TITLES:
            continue
        frappe.db.set_value("Notification Log", notification_name, "read", 1, update_modified=False)
        changed += 1
    return {"marked_read": changed}


def _referral_counts(Appointment, scope, first, last):
    query = frappe.qb.from_(Appointment).select(Appointment.referrals_made)
    for condition in [Appointment.status == "Completed", Appointment.date_time >= first, Appointment.date_time <= last, *_conditions(Appointment, scope)]:
        query = query.where(condition)
    counts = {}
    for row in query.run(as_dict=True):
        raw = row.referrals_made
        if not raw:
            continue
        try:
            values = json.loads(raw)
        except (TypeError, ValueError):
            values = [part.strip() for part in re.split(r"[,;\n]+", str(raw))]
        if not isinstance(values, list):
            values = [values]
        for value in values:
            label = str(value).strip()
            if label:
                counts[label] = counts.get(label, 0) + 1
    return dict(sorted(counts.items(), key=lambda pair: (-pair[1], pair[0].lower())))


def _appointment_trends(scope, first, last):
    params = [first, last]
    client_filter = ""
    if scope == "WoC":
        placeholders = ", ".join(["%s"] * len(WOC_STREAMS))
        client_filter = f" AND client_id IN (SELECT name FROM `tabClient` WHERE programme_stream IN ({placeholders}))"
        params.extend(WOC_STREAMS)
    rows = frappe.db.sql(
        """SELECT DATE(date_time) AS day, status, COUNT(*) AS n
           FROM `tabAppointment`
           WHERE date_time >= %s AND date_time <= %s""" + client_filter +
        " GROUP BY DATE(date_time), status ORDER BY day",
        params,
        as_dict=True,
    )
    by_day = {}
    for row in rows:
        day = str(row.day)
        by_day.setdefault(day, {})[row.status or "Unspecified"] = row.n
    return [{"date": day, "statuses": statuses, "total": sum(statuses.values())} for day, statuses in sorted(by_day.items())]


@frappe.whitelist()
def programme_summary(date_from=None, date_to=None):
    """Return aggregate-only monitoring data for programme managers."""
    require_roles(KRCTI_PM, WOC_PM, ADMIN_ROLE)
    scope = _scope()
    start, end = _range(date_from, date_to)
    first, last = f"{start} 00:00:00", f"{end} 23:59:59"
    Client, Appointment, Survey = (frappe.qb.DocType(n) for n in ("Client", "Appointment", "Baseline Survey"))
    client_scope = _conditions(Client, scope, "name")
    appointment_scope = _conditions(Appointment, scope)
    survey_scope = _conditions(Survey, scope)
    in_range = (Appointment.date_time >= first, Appointment.date_time <= last)
    baseline_range = (Survey.creation >= first, Survey.creation <= last)
    now = now_datetime()

    caseload = _group(Client, "case_status", *client_scope)
    total_clients = sum(caseload.values())
    sessions = _group(Appointment, "mode_of_contact", Appointment.status == "Completed", *in_range, *appointment_scope)
    appointment_statuses = _group(Appointment, "status", *in_range, *appointment_scope)

    # A pending follow-up is any follow-up appointment that is currently Scheduled (including upcoming and overdue)
    # or a client whose case status is marked as 'Follow-Up Pending'.
    scheduled_followups = _group(
        Appointment, "status", Appointment.session_type == "Follow-Up", Appointment.status == "Scheduled",
        *appointment_scope,
    ).get("Scheduled", 0)
    pending_case_clients = caseload.get("Follow-Up Pending", 0)
    pending_followups = max(scheduled_followups, pending_case_clients) or (scheduled_followups + pending_case_clients)

    result = {
        "scope": scope,
        "range": {"from": str(start), "to": str(end)},
        "total_clients": total_clients,
        "caseload": {s: caseload.get(s, 0) for s in ("Active", "Follow-Up Pending", "Closed")},
        "pending_followups": pending_followups,
        "scheduled_followups": scheduled_followups,
        "sessions_by_mode": {mode: sessions.get(mode, 0) for mode in MODES},
        "completed_sessions": appointment_statuses.get("Completed", 0),
        "appointments_by_status": appointment_statuses,
        "appointment_trends": _appointment_trends(scope, first, last),
        "baseline": _group(Survey, "status", *baseline_range, *survey_scope),
        "referrals": _referral_counts(Appointment, scope, first, last),
        "by_counsellor": None,
    }

    # Cumulative dashboard aggregates use the same programme scope, across all time.
    all_completed = frappe.get_all(
        "Appointment", filters={"status": "Completed"},
        fields=["client_id", "date_time", "mode_of_contact"], limit=0,
    )
    client_rows = frappe.get_all(
        "Client", filters={"programme_stream": ["in", WOC_STREAMS]} if scope == "WoC" else {},
        fields=["name", "full_name", "scholar_code", "cohort", "age", "date_of_birth", "gender", "institution", "course_programme", "study_program"],
        limit=0,
    )
    client_lookup = {row.name: row for row in client_rows}
    if scope == "WoC":
        all_completed = [row for row in all_completed if row.client_id in client_lookup]
    for row in client_rows:
        if row.date_of_birth:
            row.age = calculate_age(row.date_of_birth)

    def counts(values):
        output = {}
        for value in values:
            if value:
                output[value] = output.get(value, 0) + 1
        return output

    result["baseline_profiles"] = [
        {"name": row.name, "full_name": row.full_name, "scholar_code": row.scholar_code,
         "cohort": row.cohort, "age": row.age, "gender": row.gender, "institution": row.institution,
         "course": row.course_programme or row.study_program}
        for row in client_rows
    ]
    result["cumulative_sessions"] = len(all_completed)
    result["sessions_by_month"] = counts(
        getdate(row.date_time).strftime("%b %Y") for row in all_completed if row.date_time
    )
    sessions_by_client = counts(row.client_id for row in all_completed)
    result["sessions_by_scholar"] = sorted((
        {"client_id": client_id, "scholar_code": client_lookup.get(client_id, {}).get("scholar_code") or client_id, "sessions": count}
        for client_id, count in sessions_by_client.items()
    ), key=lambda row: (-row["sessions"], row["scholar_code"]))
    result["sessions_by_gender"] = counts(
        client_lookup[row.client_id].gender for row in all_completed
        if row.client_id in client_lookup
    )
    result["sessions_by_institution"] = counts(
        client_lookup[row.client_id].institution for row in all_completed
        if row.client_id in client_lookup
    )
    result["sessions_by_contact_mode"] = counts(row.mode_of_contact for row in all_completed)
    result["counsellor_observations"] = {}
    observation_fields = ("followup_evident_changes_present", "followup_mood_affect", "followup_wellbeing_rating")
    observation_rows = frappe.get_all(
        "Appointment", filters={"status": "Completed"}, fields=["client_id", *observation_fields], limit=0,
    )
    if scope == "WoC":
        observation_rows = [row for row in observation_rows if row.client_id in client_lookup]
    for field in observation_fields:
        answers = counts(row.get(field) for row in observation_rows)
        response_count = sum(answers.values())
        result["counsellor_observations"][field] = {
            "responses": response_count, "answers": answers,
            "percentages": {answer: round(n * 100 / response_count, 1) for answer, n in answers.items()} if response_count else {},
        }

    names = _names(_counsellor_names())
    open_cases = _group(Client, "assigned_counsellor", Client.case_status != "Closed", *client_scope)
    done = _group(Appointment, "counsellor_id", Appointment.status == "Completed", *in_range, *appointment_scope)
    upcoming = _group(Appointment, "counsellor_id", Appointment.status == "Scheduled", Appointment.date_time >= now, *appointment_scope)
    overdue = _group(Appointment, "counsellor_id", Appointment.status == "Scheduled", Appointment.date_time < now, *appointment_scope)
    result["by_counsellor"] = sorted(
        ({
			"counsellor_id": user,
            "counsellor": names[user],
            "active_caseload": open_cases.get(user, 0),
            "completed_in_range": done.get(user, 0),
            "upcoming": upcoming.get(user, 0),
            "overdue": overdue.get(user, 0),
        } for user in names),
        key=lambda row: row["counsellor"],
    )
    return result


def _analysis_distribution(rows, field, split=False):
    counts = {}
    for row in rows:
        value = row.get(field)
        if value in (None, ""):
            continue
        values = value if isinstance(value, (list, tuple)) else [value]
        if split and isinstance(value, str):
            try:
                parsed = json.loads(value)
                values = parsed if isinstance(parsed, list) else [parsed]
            except (TypeError, ValueError):
                values = re.split(r"[,;\n]+", value)
        for item in values:
            label = str(item or "").strip()
            if label:
                counts[label] = counts.get(label, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold())))


def _numeric_summary(rows, field):
    values = []
    for row in rows:
        try:
            value = float(row.get(field))
        except (TypeError, ValueError):
            continue
        if value >= 0:
            values.append(value)
    values.sort()
    n = len(values)
    if not n:
        return {"n": 0, "mean": None, "median": None, "min": None, "max": None}
    middle = n // 2
    median = values[middle] if n % 2 else (values[middle - 1] + values[middle]) / 2
    return {"n": n, "mean": round(sum(values) / n, 2), "median": round(median, 2), "min": values[0], "max": values[-1]}


# ---------------------------------------------------------------------------
# HOW TO APPLY
# In oversight.py, DELETE the existing `programme_analysis` function (the block
# that starts at `@frappe.whitelist() def programme_analysis():` and ends just
# before `EXPORT_DATASETS = {`). Paste everything below in its place.
# `_analysis_distribution` and `_numeric_summary` stay exactly as they are,
# above this block. No new imports are needed.
# ---------------------------------------------------------------------------

ANALYSIS_TABS = ("overview", "clients", "baseline", "sessions")
ANALYSIS_DATE_KEYS = ("date_from", "date_to")
# Filters that map straight onto a Client column
ANALYSIS_CLIENT_KEYS = (
    "cohort", "gender", "institution", "programme_stream", "institution_county", "county_location",
    "case_status", "disability_status", "refugee_status", "referral_source", "course_programme", "year_of_study",
)
# Whitelist of filters each tab accepts. Anything else is rejected.
ANALYSIS_FILTER_KEYS = {
    "overview": {*ANALYSIS_DATE_KEYS, "cohort", "institution", "gender", "programme_stream", "counsellor"},
    "clients": {*ANALYSIS_DATE_KEYS, "cohort", "gender", "age_band", "institution", "institution_county", "county_location",
                "case_status", "assignment", "counsellor", "disability_status", "refugee_status", "referral_source", "programme_stream"},
    "baseline": {*ANALYSIS_DATE_KEYS, "cohort", "gender", "age_band", "institution", "course_programme", "year_of_study",
                 "cycle", "wellbeing_self_rating", "stress_frequency", "counsellor"},
    "sessions": {*ANALYSIS_DATE_KEYS, "counsellor", "mode", "session_type", "urgency_level", "needs_follow_up",
                 "institution", "gender", "cohort"},
}
ANALYSIS_AGE_BANDS = ("Under 18", "18–24", "25–34", "35+")
ANALYSIS_ORDERS = {
    "wellbeing_self_rating": ["Excellent", "Very good", "Good", "Fair", "Poor", "Very poor", "Bad"],
    "stress_frequency": ["Never", "Sometimes", "Often", "Almost always"],
}
ANALYSIS_MAX_VALUES = 50
IN_PERSON_MODE = re.compile(r"physical|in person|face.to.face|school campaign", re.I)


def _text(value):
    return "" if value is None else str(value)


def _age_band(age):
    if age is None:
        return None
    return "Under 18" if age < 18 else "18–24" if age <= 24 else "25–34" if age <= 34 else "35+"


def _session_mode(value):
    return "In person" if IN_PERSON_MODE.search(_text(value)) else "Virtual"


def _yes_no(value):
    return "Yes" if _text(value).strip().lower() in ("1", "yes", "true") else "No"


def _in_date_range(value, start, end):
    if not start and not end:
        return True
    if not value:
        return False
    day = getdate(value)
    return (not start or day >= start) and (not end or day <= end)


def _analysis_filters(tab, raw, scope):
    """Validate and normalise the filters for one tab. Unknown keys are rejected."""
    selected = _export_json(raw, {})
    if not isinstance(selected, dict):
        frappe.throw(_("Analytics filters are invalid."))
    unknown = set(selected) - ANALYSIS_FILTER_KEYS[tab]
    if unknown:
        frappe.throw(_("These filters are not available on this tab: {0}").format(", ".join(sorted(unknown))))
    clean = {}
    for key, value in selected.items():
        if key in ANALYSIS_DATE_KEYS:
            if value in (None, ""):
                continue
            try:
                clean[key] = str(getdate(value))
            except Exception:
                frappe.throw(_("Enter a valid date."))
            continue
        values = value if isinstance(value, list) else [value]
        if len(values) > ANALYSIS_MAX_VALUES:
            frappe.throw(_("Choose up to {0} values per filter.").format(ANALYSIS_MAX_VALUES))
        values = [" ".join(str(item).split())[:120] for item in values if item not in (None, "")]
        values = list(dict.fromkeys(item for item in values if item))
        if values:
            clean[key] = values
    if clean.get("date_from") and clean.get("date_to") and clean["date_from"] > clean["date_to"]:
        frappe.throw(_("The start date must be on or before the end date."))
    if scope == "WoC" and any(stream not in WOC_STREAMS for stream in clean.get("programme_stream", [])):
        frappe.throw(_("Choose a programme stream available in your scope."), frappe.PermissionError)
    return clean


@frappe.whitelist()
def programme_analysis(tab="overview", filters=None):
    """Aggregate-only profile, verified baseline and completed-session analysis.

    `tab` decides which filters apply (and what the date range means):
      overview  activity period (sessions and baselines; clients are not date-filtered)
      clients   registration date
      baseline  baseline submission date
      sessions  session date
    Client-level filters restrict the client set first; baselines and sessions are then limited to those clients.
    """
    require_roles(KRCTI_PM, WOC_PM, ADMIN_ROLE)
    scope = _scope()
    tab = tab if tab in ANALYSIS_TABS else "overview"
    applied = _analysis_filters(tab, filters, scope)
    start = getdate(applied["date_from"]) if applied.get("date_from") else None
    end = getdate(applied["date_to"]) if applied.get("date_to") else None

    # ---- Clients: scope, then client-level filters --------------------------------
    clients = frappe.get_all(
        "Client", filters={"programme_stream": ["in", WOC_STREAMS]} if scope == "WoC" else {},
        fields=["name", "full_name", "scholar_code", "age", "date_of_birth", "gender", "institution", "year_of_study", "study_program", "course_programme", "study_programme", "programme_stream", "cohort", "institution_county", "county_location", "case_status", "disability_status", "refugee_status", "referral_source", "assigned_counsellor", "creation"],
        limit=0,
    )
    for row in clients:
        if row.date_of_birth:
            row.age = calculate_age(row.date_of_birth)

    client_level = False
    for key in ANALYSIS_CLIENT_KEYS:
        if applied.get(key):
            client_level = True
            wanted = set(applied[key])
            clients = [row for row in clients if _text(row.get(key)) in wanted]
    if applied.get("age_band"):
        client_level = True
        wanted = set(applied["age_band"])
        clients = [row for row in clients if _age_band(row.age) in wanted]
    if applied.get("assignment"):
        client_level = True
        wanted = set(applied["assignment"])
        clients = [row for row in clients if ("Assigned" if row.get("assigned_counsellor") else "Unassigned") in wanted]
    if tab != "sessions" and applied.get("counsellor"):
        client_level = True
        wanted = set(applied["counsellor"])
        clients = [row for row in clients if row.get("assigned_counsellor") in wanted]
    if tab == "clients" and (start or end):
        client_level = True
        clients = [row for row in clients if _in_date_range(row.creation, start, end)]

    # Only restrict baselines and sessions to the client set when it can differ from "everyone".
    restrict = scope == "WoC" or client_level
    allowed_clients = {row.name for row in clients}

    total_clients = len(clients)
    client_analysis = {
        "total": total_clients,
        "age": _numeric_summary(clients, "age"),
        "age_bands": _analysis_distribution([
            {"age_band": _age_band(row.age)} for row in clients if row.age is not None
        ], "age_band"),
        "distributions": {field: _analysis_distribution(clients, field) for field in (
            "gender", "institution", "year_of_study", "study_program", "course_programme", "study_programme",
            "programme_stream", "cohort", "institution_county", "county_location", "case_status",
            "disability_status", "refugee_status", "referral_source",
        )},
        "assigned": sum(1 for row in clients if row.get("assigned_counsellor")),
        "unassigned": sum(1 for row in clients if not row.get("assigned_counsellor")),
        "scholars": [
            {"name": row.name, "full_name": row.full_name, "scholar_code": row.scholar_code, "cohort": row.cohort,
             "age": row.age, "gender": row.gender, "institution": row.institution,
             "course_programme": row.course_programme, "study_program": row.study_program}
            for row in clients
        ],
    }

    # ---- Baselines ---------------------------------------------------------------
    surveys = frappe.get_all(
        "Baseline Survey",
        fields=["client_id", "cycle", "creation", "consent", "status", "review_status", "wellbeing_self_rating", "stress_frequency", "main_concerns", "support_availability", "coping_ability", "coping_behaviour", "interest_in_support", "preferred_support_type", "willingness_for_followup", "marital_status", "dependants", "conflict_exposure"],
        order_by="cycle desc, creation desc", limit=0,
    )
    if restrict:
        surveys = [row for row in surveys if row.client_id in allowed_clients]
    if tab in ("overview", "baseline") and (start or end):
        surveys = [row for row in surveys if _in_date_range(row.creation, start, end)]
    if tab == "baseline" and applied.get("cycle"):
        wanted = set(applied["cycle"])
        surveys = [row for row in surveys if _text(row.cycle) in wanted]
    latest_survey_by_client = {}
    for row in surveys:
        latest_survey_by_client.setdefault(row.client_id, row)
    latest_surveys = list(latest_survey_by_client.values())
    if tab == "baseline":
        for key in ("wellbeing_self_rating", "stress_frequency"):
            if applied.get(key):
                wanted = set(applied[key])
                latest_surveys = [row for row in latest_surveys if _text(row.get(key)) in wanted]
    verified_surveys = [row for row in latest_surveys if row.consent == "Consented" and row.status == "Completed" and row.review_status == "Verified"]
    baseline_fields = (
        "wellbeing_self_rating", "stress_frequency", "main_concerns", "support_availability", "coping_ability",
        "coping_behaviour", "interest_in_support", "preferred_support_type", "willingness_for_followup",
        "marital_status", "conflict_exposure",
    )
    baseline_analysis = {
        "verified_clients": len(verified_surveys),
        "completed_baselines": sum(1 for row in latest_surveys if row.consent == "Consented" and row.status == "Completed"),
        "latest_cycle_status": _analysis_distribution(latest_surveys, "review_status"),
        "dependants": _numeric_summary(verified_surveys, "dependants"),
        "distributions": {field: _analysis_distribution(verified_surveys, field, split=(field == "main_concerns")) for field in baseline_fields},
        "ordinal_scores": {},
        "scholars": [],
    }
    verified_by_client = {row.client_id: row for row in verified_surveys}
    baseline_profile_fields = (
        "consent", "declined_reason", "wellbeing_self_rating", "stress_frequency", "main_concerns", "main_concerns_other",
        "support_availability", "coping_ability", "coping_behaviour", "coping_behaviour_other", "future_goals",
        "interest_in_support", "preferred_support_type", "willingness_for_followup", "additional_support_needs",
        "marital_status", "has_children", "number_of_children", "children_ages", "family_status",
        "family_abandonment_neglect", "domestic_abuse_victim", "dependants", "conflict_exposure", "exposure_details",
    )
    for client in clients:
        survey = verified_by_client.get(client.name)
        if not survey:
            continue
        profile = {field: client.get(field) for field in (
            "name", "full_name", "scholar_code", "cohort", "age", "gender", "institution", "course_programme",
            "study_program", "study_programme", "year_of_study", "assigned_counsellor", "disability_status", "refugee_status",
        )}
        profile.update({field: survey.get(field) for field in baseline_profile_fields})
        profile["cycle"] = survey.cycle
        baseline_analysis["scholars"].append(profile)
    ordinal_maps = {
        "wellbeing_self_rating": {"Bad": 1, "Fair": 2, "Good": 3, "Very good": 4, "Excellent": 5},
        "coping_ability": {"Bad": 1, "Fair": 2, "Good": 3, "Very good": 4, "Excellent": 5},
        "coping_behaviour": {"Bad": 1, "Fair": 2, "Good": 3, "Very good": 4, "Excellent": 5},
    }
    for field, mapping in ordinal_maps.items():
        values = [mapping[row.get(field)] for row in verified_surveys if row.get(field) in mapping]
        values.sort()
        if values:
            n = len(values)
            mid = n // 2
            median = values[mid] if n % 2 else (values[mid - 1] + values[mid]) / 2
            baseline_analysis["ordinal_scores"][field] = {"n": n, "mean": round(sum(values) / n, 2), "median": median, "scale": "1=lowest, 5=highest"}

    # ---- Completed sessions ------------------------------------------------------
    appointments = frappe.get_all(
        "Appointment", filters={"status": "Completed"},
        fields=["client_id", "counsellor_id", "date_time", "creation", "session_type", "mode_of_contact", "duration_minutes", "presenting_issues", "other_presenting_issue", "issue_subclassifications", "interventions_applied", "linkages", "linkage_other", "linkage_description", "linkage_comments", "next_follow_up_date", "referrals_made", "urgency_level", "needs_follow_up", "followup_new_issues_present", "followup_new_presenting_issues", "followup_evident_changes_present", "followup_mood_affect", "followup_wellbeing_rating", "followup_stress_frequency", "followup_engagement_level", "followup_risk_concerns", "session_details", "pss_adequately_addressed", "participant_challenges", "counsellor_challenges", "notes", "risk_assessment", "follow_up_plan", "progress_previous_goals", "followup_goals_discussed", "followup_challenges", "followup_new_issues", "followup_evident_changes", "followup_coping_support", "followup_support_effectiveness", "followup_additional_support", "counsellor_observations", "next_session_focus", "followup_recommendations", "followup_takeaways", "followup_action"],
        order_by="date_time desc, creation desc",
        limit=0,
    )
    if restrict:
        appointments = [row for row in appointments if row.client_id in allowed_clients]
    if tab in ("overview", "sessions") and (start or end):
        appointments = [row for row in appointments if _in_date_range(row.date_time, start, end)]
    if tab == "sessions":
        if applied.get("counsellor"):
            wanted = set(applied["counsellor"])
            appointments = [row for row in appointments if row.counsellor_id in wanted]
        if applied.get("mode"):
            wanted = set(applied["mode"])
            appointments = [row for row in appointments if row.mode_of_contact and _session_mode(row.mode_of_contact) in wanted]
        if applied.get("session_type"):
            wanted = set(applied["session_type"])
            appointments = [row for row in appointments if _text(row.session_type) in wanted]
        if applied.get("urgency_level"):
            wanted = set(applied["urgency_level"])
            appointments = [row for row in appointments if _text(row.urgency_level) in wanted]
        if applied.get("needs_follow_up"):
            wanted = set(applied["needs_follow_up"])
            appointments = [row for row in appointments if _yes_no(row.needs_follow_up) in wanted]

    latest_urgency_by_client = {}
    for row in appointments:
        if row.client_id:
            latest_urgency_by_client.setdefault(row.client_id, row.urgency_level)
    completed_by_client = _analysis_distribution([
        {"client_id": row.client_id} for row in appointments if row.client_id
    ], "client_id")
    for profile in baseline_analysis["scholars"]:
        profile["sessions"] = completed_by_client.get(profile["name"], 0)
        profile["priority_scholar"] = latest_urgency_by_client.get(profile["name"]) in ("High", "Immediate")
    session_fields = (
        "session_type", "mode_of_contact", "urgency_level", "needs_follow_up", "followup_new_issues_present",
        "followup_new_presenting_issues", "followup_evident_changes_present", "followup_mood_affect",
        "followup_wellbeing_rating", "followup_stress_frequency", "followup_engagement_level", "followup_risk_concerns",
    )
    narrative_fields = (
        "session_details", "pss_adequately_addressed", "participant_challenges", "counsellor_challenges", "notes", "presenting_issues", "issue_subclassifications", "interventions_applied",
        "referrals_made", "risk_assessment", "follow_up_plan", "progress_previous_goals", "followup_goals_discussed",
        "followup_challenges", "followup_new_issues", "followup_evident_changes", "followup_coping_support",
        "followup_support_effectiveness", "followup_additional_support", "counsellor_observations",
        "next_session_focus", "followup_recommendations", "followup_takeaways", "followup_action",
    )
    client_lookup = {row.name: row for row in clients}
    sessions_by_client = _analysis_distribution([
        {"client_id": row.client_id} for row in appointments if row.client_id
    ], "client_id")
    session_analysis = {
        "completed_sessions": len(appointments),
        "followup_sessions": sum(1 for row in appointments if row.session_type == "Follow-Up"),
        "duration_minutes": _numeric_summary(appointments, "duration_minutes"),
        "distributions": {field: _analysis_distribution(appointments, field) for field in session_fields},
        "form_completion": {field: sum(1 for row in appointments if row.get(field)) for field in narrative_fields},
        "clients_served": len({row.client_id for row in appointments if row.client_id}),
        "by_month": _analysis_distribution([
            {"month": getdate(row.date_time).strftime("%Y-%m")} for row in appointments if row.date_time
        ], "month"),
        "by_scholar": [],
        "by_gender": {},
        "by_institution": {},
        "by_mode": {},
        "scholar_frequency": {},
        "by_counsellor": [],
        "observation_summary": {},
    }
    session_analysis["by_gender"] = _analysis_distribution([
        {"gender": client_lookup[row.client_id].gender} for row in appointments
        if row.client_id in client_lookup and client_lookup[row.client_id].gender
    ], "gender")
    session_analysis["by_institution"] = _analysis_distribution([
        {"institution": client_lookup[row.client_id].institution} for row in appointments
        if row.client_id in client_lookup and client_lookup[row.client_id].institution
    ], "institution")
    session_analysis["by_mode"] = _analysis_distribution(appointments, "mode_of_contact")
    scholar_counts = {}
    for row in appointments:
        if not row.client_id:
            continue
        info = scholar_counts.setdefault(row.client_id, {"sessions": 0, "followup_sessions": 0})
        info["sessions"] += 1
        if row.session_type == "Follow-Up":
            info["followup_sessions"] += 1
    session_analysis["by_scholar"] = sorted((
        {
            "client_id": client_id,
            "full_name": client_lookup.get(client_id, {}).get("full_name") or client_id,
            "scholar_code": client_lookup.get(client_id, {}).get("scholar_code") or client_id,
            "sessions": info["sessions"],
            "followup_sessions": info["followup_sessions"],
        }
        for client_id, info in scholar_counts.items()
    ), key=lambda row: (-row["sessions"], row["scholar_code"]))
    frequency = {}
    for count in sessions_by_client.values():
        bucket = f"{count}+ sessions" if count >= 5 else f"{count} session{'s' if count != 1 else ''}"
        frequency[bucket] = frequency.get(bucket, 0) + 1
    session_analysis["scholar_frequency"] = frequency
    counsellor_counts = {}
    for row in appointments:
        key = row.counsellor_id or "Unassigned"
        info = counsellor_counts.setdefault(key, {"counsellor_id": row.counsellor_id, "sessions": 0, "clients": set()})
        info["sessions"] += 1
        if row.client_id:
            info["clients"].add(row.client_id)
    counsellor_names = _names(set(counsellor_counts) - {"Unassigned"})
    session_analysis["by_counsellor"] = sorted((
        {"counsellor_id": key if key != "Unassigned" else None,
         "counsellor": counsellor_names.get(key, key), "sessions": info["sessions"], "clients": len(info["clients"])}
        for key, info in counsellor_counts.items()
    ), key=lambda row: (-row["clients"], row["counsellor"].casefold()))
    for field in ("urgency_level", "followup_evident_changes_present", "needs_follow_up"):
        answers = _analysis_distribution(appointments, field)
        denominator = sum(answers.values())
        session_analysis["observation_summary"][field] = {
            "responses": denominator,
            "answers": answers,
            "percentages": {answer: round(count * 100 / denominator, 1) for answer, count in answers.items()} if denominator else {},
        }
    return {
        "scope": scope, "tab": tab, "filters": applied,
        "clients": client_analysis, "baseline": baseline_analysis, "sessions": session_analysis,
    }


def _filter_options(values, labels=None, order=None):
    """Distinct, sorted {value, label} pairs for a dropdown."""
    unique = {_text(value).strip() for value in values if value not in (None, "")}
    unique.discard("")

    def sort_key(value):
        if order and value in order:
            return (0, order.index(value), "")
        if value.isdigit():
            return (1, int(value), "")
        return (2, 0, value.casefold())

    return [{"value": value, "label": (labels or {}).get(value, value)} for value in sorted(unique, key=sort_key)]


@frappe.whitelist()
def programme_analysis_filter_options():
    """Dropdown values for the Analytics filters. Always computed from unfiltered, in-scope data."""
    require_roles(KRCTI_PM, WOC_PM, ADMIN_ROLE)
    scope = _scope()
    clients = frappe.get_all(
        "Client", filters={"programme_stream": ["in", WOC_STREAMS]} if scope == "WoC" else {},
        fields=["name", "gender", "institution", "programme_stream", "institution_county", "county_location", "case_status",
                "disability_status", "refugee_status", "referral_source", "course_programme", "year_of_study", "cohort", "assigned_counsellor"],
        limit=0,
    )
    allowed = {row.name for row in clients}
    in_scope = lambda row: scope != "WoC" or row.client_id in allowed  # noqa: E731

    surveys = [row for row in frappe.get_all("Baseline Survey", fields=["client_id", "cycle", "wellbeing_self_rating", "stress_frequency"], limit=0) if in_scope(row)]
    sessions = [row for row in frappe.get_all("Appointment", filters={"status": "Completed"}, fields=["client_id", "counsellor_id", "session_type", "urgency_level"], limit=0) if in_scope(row)]

    counsellor_ids = {row.assigned_counsellor for row in clients if row.assigned_counsellor} | {row.counsellor_id for row in sessions if row.counsellor_id}
    if scope != "WoC":
        counsellor_ids |= _counsellor_names()
    names = _names(counsellor_ids)
    counsellors = sorted(
        ({"value": user, "label": names.get(user) or user} for user in counsellor_ids),
        key=lambda option: option["label"].casefold(),
    )

    yes_no_labels = {"1": "Yes", "0": "No"}
    return {
        "scope": scope,
        "cohort": _filter_options((row.cohort for row in clients)),
        "gender": _filter_options(row.gender for row in clients),
        "institution": _filter_options(row.institution for row in clients),
        "programme_stream": _filter_options(row.programme_stream for row in clients),
        "institution_county": _filter_options(row.institution_county for row in clients),
        "county_location": _filter_options(row.county_location for row in clients),
        "case_status": _filter_options(row.case_status for row in clients),
        "disability_status": _filter_options((row.disability_status for row in clients), yes_no_labels),
        "refugee_status": _filter_options((row.refugee_status for row in clients), yes_no_labels),
        "referral_source": _filter_options(row.referral_source for row in clients),
        "course_programme": _filter_options(row.course_programme for row in clients),
        "year_of_study": _filter_options(row.year_of_study for row in clients),
        "age_band": [{"value": band, "label": band} for band in ANALYSIS_AGE_BANDS],
        "assignment": [{"value": "Assigned", "label": "Assigned"}, {"value": "Unassigned", "label": "Unassigned"}],
        "counsellor": counsellors,
        "cycle": _filter_options(row.cycle for row in surveys),
        "wellbeing_self_rating": _filter_options((row.wellbeing_self_rating for row in surveys), order=ANALYSIS_ORDERS["wellbeing_self_rating"]),
        "stress_frequency": _filter_options((row.stress_frequency for row in surveys), order=ANALYSIS_ORDERS["stress_frequency"]),
        "mode": [{"value": "In person", "label": "In person"}, {"value": "Virtual", "label": "Virtual"}],
        "session_type": _filter_options(row.session_type for row in sessions),
        "urgency_level": _filter_options((row.urgency_level for row in sessions), order=["Low", "Medium", "Moderate", "High", "Immediate"]),
        "needs_follow_up": [{"value": "Yes", "label": "Yes"}, {"value": "No", "label": "No"}],
    }


EXPORT_DATASETS = {
    "clients": ("Client", "Clients", ["name", "full_name", "scholar_code", "cohort", "case_status", "assigned_counsellor", "institution", "creation", "modified"]),
    "counsellors": ("User", "Counsellors", ["name", "full_name", "email", "enabled", "creation", "modified"]),
    "sessions": ("Appointment", "Session Records", ["name", "client_id", "client_name", "scholar_code", "counsellor_id", "counsellor_name", "date_time", "end_time", "session_type", "mode_of_contact", "status", "creation", "modified"]),
    "baselines": ("Baseline Survey", "Baseline Surveys", ["name", "client_id", "cycle", "status", "review_status", "consent", "completed_on", "creation", "modified"]),
}
EXPORT_EXCLUDED_FIELDS = {"password", "api_key", "api_secret", "reset_password_key", "last_password_reset_key"}
EXPORT_MAX_ROWS = 25000


def _export_columns(data_type):
    if data_type not in EXPORT_DATASETS:
        frappe.throw(_("Choose a valid data export type."))
    doctype, _label, _default_fields = EXPORT_DATASETS[data_type]
    meta = frappe.get_meta(doctype)
    fields_by_name = {field.fieldname: field for field in meta.fields if field.fieldname}
    columns = []
    for fieldname in meta.get_valid_columns():
        if fieldname in EXPORT_EXCLUDED_FIELDS:
            continue
        field = fields_by_name.get(fieldname)
        columns.append({
            "field": fieldname,
            "label": (field.label if field and field.label else fieldname.replace("_", " ").title()),
            "fieldtype": field.fieldtype if field else ("Datetime" if fieldname in {"creation", "modified"} else "Data"),
        })
    available = {column["field"] for column in columns}
    for field in meta.fields:
        if field.fieldtype == "Table" and field.fieldname not in available:
            columns.append({"field": field.fieldname, "label": field.label or field.fieldname.replace("_", " ").title(), "fieldtype": "Table"})
    return doctype, columns


def _export_json(value, default):
    if not value:
        return default
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (TypeError, ValueError):
            frappe.throw(_("Export options are invalid."))
    return value


def _programme_export_filters(data_type, selected_filters):
    doctype = EXPORT_DATASETS[data_type][0]
    filters = {}
    or_filters = None
    scope = _scope()
    if doctype == "Client":
        if scope == "WoC":
            filters["programme_stream"] = ["in", WOC_STREAMS]
        for field in ("cohort", "case_status", "assigned_counsellor", "programme_stream", "institution"):
            value = str(selected_filters.get(field) or "").strip()
            if value:
                if field == "programme_stream" and scope == "WoC" and value not in WOC_STREAMS:
                    frappe.throw(_("Choose a programme stream available in your scope."), frappe.PermissionError)
                filters[field] = value
        search = " ".join(str(selected_filters.get("search") or "").split())[:80]
        if search:
            like = f"%{search}%"
            or_filters = [["Client", field, "like", like] for field in ("name", "full_name", "scholar_code", "phone_number", "institution")]
    elif doctype == "User":
        counsellors = _counsellor_names()
        if scope == "WoC":
            client_filters = {"programme_stream": ["in", WOC_STREAMS]}
            counsellors = set(frappe.get_all("Client", filters=client_filters, pluck="assigned_counsellor", limit=0)) & counsellors
        filters["name"] = ["in", sorted(counsellors)]
        enabled = selected_filters.get("enabled")
        if enabled in ("0", "1", 0, 1):
            filters["enabled"] = int(enabled)
        search = " ".join(str(selected_filters.get("search") or "").split())[:80]
        if search:
            like = f"%{search}%"
            or_filters = [["User", field, "like", like] for field in ("name", "full_name", "email")]
    else:
        client_ids = selected_filters.get("client_ids") or []
        if isinstance(client_ids, str):
            client_ids = [client_ids]
        if not isinstance(client_ids, list) or len(client_ids) > 1000:
            frappe.throw(_("Select up to 1,000 clients per export."))
        client_filters = {"programme_stream": ["in", WOC_STREAMS]} if scope == "WoC" else {}
        if client_ids:
            available = set(frappe.get_all("Client", filters={**client_filters, "name": ["in", client_ids]}, pluck="name", limit=0))
            if available != set(client_ids):
                frappe.throw(_("One or more selected clients are outside your programme scope."), frappe.PermissionError)
            filters["client_id"] = ["in", client_ids]
        elif scope == "WoC":
            filters["client_id"] = ["in", frappe.get_all("Client", filters=client_filters, pluck="name", limit=0)]
        if doctype == "Appointment":
            for field in ("status", "session_type", "counsellor_id"):
                value = str(selected_filters.get(field) or "").strip()
                if value:
                    filters[field] = value
            date_field = "date_time"
        else:
            for field in ("cycle", "status", "review_status"):
                value = str(selected_filters.get(field) or "").strip()
                if value:
                    filters[field] = value
            date_field = "creation"
        date_from = str(selected_filters.get("date_from") or "").strip()
        date_to = str(selected_filters.get("date_to") or "").strip()
        if date_from and date_to:
            filters[date_field] = ["between", [date_from, f"{date_to} 23:59:59"]]
        elif date_from:
            filters[date_field] = [">=", date_from]
        elif date_to:
            filters[date_field] = ["<=", f"{date_to} 23:59:59"]
    return filters, or_filters


@frappe.whitelist()
def programme_export_options():
    require_roles(KRCTI_PM, WOC_PM, ADMIN_ROLE)
    datasets = {}
    for data_type, (_doctype, label, defaults) in EXPORT_DATASETS.items():
        doctype, columns = _export_columns(data_type)
        available = {column["field"] for column in columns}
        datasets[data_type] = {
            "label": label,
            "fields": columns,
            "defaults": [field for field in defaults if field in available],
        }
    counsellor_ids = sorted(_counsellor_names())
    if _scope() == "WoC":
        counsellor_ids = sorted(set(frappe.get_all("Client", filters={"programme_stream": ["in", WOC_STREAMS]}, pluck="assigned_counsellor", limit=0)) & set(counsellor_ids))
    counsellors = frappe.get_all("User", filters={"name": ["in", counsellor_ids]}, fields=["name", "full_name"], order_by="full_name asc", limit=0) if counsellor_ids else []
    return {
        "datasets": datasets,
        "cohorts": [str(number) for number in range(1, 10)],
        "case_statuses": ["Active", "Follow-Up Pending", "Closed"],
        "session_statuses": ["Scheduled", "Completed", "Cancelled"],
        "session_types": [value for value in frappe.get_meta("Appointment").get_field("session_type").options.split("\n") if value],
        "baseline_cycles": sorted({value for value in frappe.get_all("Baseline Survey", pluck="cycle", limit=0) if value}, key=lambda value: str(value)),
        "baseline_statuses": [value for value in frappe.get_meta("Baseline Survey").get_field("status").options.split("\n") if value],
        "baseline_review_statuses": [value for value in frappe.get_meta("Baseline Survey").get_field("review_status").options.split("\n") if value],
        "programme_streams": sorted({value for value in frappe.get_all("Client", filters={"programme_stream": ["in", WOC_STREAMS]} if _scope() == "WoC" else {}, pluck="programme_stream", limit=0) if value}),
        "counsellors": [{"value": row.name, "label": row.full_name or row.name} for row in counsellors],
    }


@frappe.whitelist()
def programme_export_client_options(search=None):
    require_roles(KRCTI_PM, WOC_PM, ADMIN_ROLE)
    search = " ".join(str(search or "").split())[:80]
    filters = {"programme_stream": ["in", WOC_STREAMS]} if _scope() == "WoC" else {}
    or_filters = None
    if search:
        like = f"%{search}%"
        or_filters = [["Client", field, "like", like] for field in ("name", "full_name", "scholar_code")]
    return frappe.get_all(
        "Client", filters=filters, or_filters=or_filters,
        fields=["name", "full_name", "scholar_code"], order_by="full_name asc", start=0, page_length=50,
    )


@frappe.whitelist()
def programme_export_preview(data_type=None, filters=None):
    require_roles(KRCTI_PM, WOC_PM, ADMIN_ROLE)
    selected_filters = _export_json(filters, {})
    if not isinstance(selected_filters, dict):
        frappe.throw(_("Export filters are invalid."))
    doctype, _label, _defaults = EXPORT_DATASETS.get(data_type, (None, None, None))
    if not doctype:
        frappe.throw(_("Choose a valid data export type."))
    query_filters, or_filters = _programme_export_filters(data_type, selected_filters)
    count = len(frappe.get_all(doctype, filters=query_filters, or_filters=or_filters, pluck="name", limit=0))
    return {"count": count, "limit": EXPORT_MAX_ROWS, "truncated": count > EXPORT_MAX_ROWS}


@frappe.whitelist()
def export_programme_data(data_type=None, filters=None, fields=None):
    require_roles(KRCTI_PM, WOC_PM, ADMIN_ROLE)
    selected_filters = _export_json(filters, {})
    selected_fields = _export_json(fields, [])
    if not isinstance(selected_filters, dict) or not isinstance(selected_fields, list) or not selected_fields:
        frappe.throw(_("Choose at least one field and valid export filters."))
    doctype, columns = _export_columns(data_type)
    allowed = {column["field"]: column["label"] for column in columns}
    if len(selected_fields) != len(set(selected_fields)) or any(field not in allowed for field in selected_fields):
        frappe.throw(_("One or more selected fields are not available for export."), frappe.PermissionError)
    query_filters, or_filters = _programme_export_filters(data_type, selected_filters)
    meta = frappe.get_meta(doctype)
    table_fields = {field: meta.get_field(field) for field in selected_fields if meta.get_field(field) and meta.get_field(field).fieldtype == "Table"}
    query_fields = list(dict.fromkeys([*selected_fields, *( ["name"] if table_fields and "name" not in selected_fields else [])]))
    query_fields = [field for field in query_fields if field not in table_fields]
    rows = frappe.get_all(
        doctype, filters=query_filters, or_filters=or_filters, fields=query_fields,
        order_by="creation desc", start=0, page_length=EXPORT_MAX_ROWS + 1,
    )
    if len(rows) > EXPORT_MAX_ROWS:
        frappe.throw(_("This export matches more than 25,000 records. Add filters before downloading."))
    child_rows_by_field = {}
    if table_fields and rows:
        record_names = [row.name for row in rows]
        for fieldname, table_field in table_fields.items():
            child_doctype = table_field.options
            child_meta = frappe.get_meta(child_doctype)
            child_columns = [field for field in child_meta.get_valid_columns() if field not in {"parent", "parenttype", "parentfield"}]
            child_rows = frappe.get_all(
                child_doctype,
                filters={"parent": ["in", record_names], "parenttype": doctype, "parentfield": fieldname},
                fields=["parent", *child_columns], order_by="parent asc, idx asc", limit=0,
            )
            grouped = {}
            for child in child_rows:
                grouped.setdefault(child.parent, []).append({field: child.get(field) for field in child_columns})
            child_rows_by_field[fieldname] = grouped
    data = [[allowed[field] for field in selected_fields]]
    for row in rows:
        values = []
        for field in selected_fields:
            if field in table_fields:
                value = child_rows_by_field[field].get(row.name, [])
            else:
                value = row.get(field)
            values.append(json.dumps(value, default=str, ensure_ascii=False) if isinstance(value, (list, dict)) else value)
        data.append(values)
    from frappe.desk.utils import provide_binary_file
    from frappe.utils.xlsxutils import make_xlsx

    label = EXPORT_DATASETS[data_type][1]
    provide_binary_file(label.replace(" ", "_"), "xlsx", make_xlsx(data, label).getvalue())


@frappe.whitelist()
def programme_calendar(date_from=None, date_to=None):
    """Calendar feed with participant codes but no names or notes, programme-scoped."""
    require_roles(KRCTI_PM, WOC_PM, ADMIN_ROLE)
    scope = _scope()
    start, end = _range(date_from, date_to)
    Appointment = frappe.qb.DocType("Appointment")
    date_condition = (
        ((Appointment.date_time >= f"{start} 00:00:00") & (Appointment.date_time <= f"{end} 23:59:59"))
        | ((Appointment.status == "Scheduled") & (Appointment.date_time < f"{start} 00:00:00"))
    )
    query = (
        frappe.qb.from_(Appointment)
        .select(Appointment.name, Appointment.client_id, Appointment.scholar_code, Appointment.counsellor_id, Appointment.date_time, Appointment.end_time,
                Appointment.session_type, Appointment.mode_of_contact, Appointment.status)
        .where(date_condition)
        .orderby(Appointment.date_time)
    )
    for condition in _conditions(Appointment, scope):
        query = query.where(condition)
    rows = query.run(as_dict=True)
    names = _names({row.counsellor_id for row in rows})
    now = now_datetime()
    client_codes = {}
    for row in rows:
        if row.client_id not in client_codes:
            client_codes[row.client_id] = row.scholar_code or frappe.db.get_value("Client", row.client_id, "scholar_code") or "Code unavailable"
    return [
        {
            "name": row.name,
            "client_id": row.client_id,
            "scholar_code": client_codes.get(row.client_id, "Code unavailable"),
            "counsellor_id": row.counsellor_id,
            "counsellor": names.get(row.counsellor_id, ""),
            "start": row.date_time,
            "end": row.end_time,
            "session_type": row.session_type,
            "mode": row.mode_of_contact,
            "status": row.status,
            "overdue": row.status == "Scheduled" and row.date_time < now,
        }
        for row in rows
    ]
