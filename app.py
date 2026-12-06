import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from src.ai_agent import AIAgent
from src.database import Database

from src.secure_queue_service import (
    SecureQueueService,
    APPROVED_ROUTES,
)

from src.security import (
    Permission,
    AuthorizationError,
)

from src.models import (
    ServiceCategory,
    CustomerStatus,
    ReviewStatus,
)


load_dotenv()


# PAGE CONFIGURATION

st.set_page_config(
    page_title="QueueAssist",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(128,128,128,0.3);
            border-radius: 12px;
            padding: 18px;
        }

        div[data-testid="stSidebar"] {
            border-right: 1px solid rgba(128,128,128,0.2);
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# INITIALIZE SECURE SERVICES

if "secure_queue_service" not in st.session_state:

    database = Database(
        os.getenv(
            "DATABASE_PATH",
            "data/queueassist.db"
        )
    )

    st.session_state.secure_queue_service = (
        SecureQueueService(
            database=database,
            ai_agent=AIAgent(),
        )
    )


service = st.session_state.secure_queue_service


# HELPER FUNCTIONS

def allowed(permission):

    return service.security.has_permission(
        service.current_user.user_id,
        permission
    )


def format_timestamp(timestamp):

    try:
        return datetime.fromisoformat(
            timestamp
        ).astimezone().strftime(
            "%b %d, %Y — %I:%M %p"
        )

    except (ValueError, TypeError):
        return timestamp


def notify(message):

    st.session_state.flash_message = message
    st.rerun()


def show_notification():

    message = st.session_state.pop(
        "flash_message",
        None
    )

    if message:
        st.success(message)


def display_statistics():

    stats = service.get_statistics()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Waiting", stats["waiting"])

    col2.metric(
        "Being Assisted",
        stats["being_assisted"]
    )

    col3.metric("Escalated", stats["escalated"])

    col4.metric("Completed", stats["completed"])


def display_queue_table(entries):

    if not entries:

        st.info("No customer tickets to display.")
        return

    rows = []

    for entry in entries:

        rows.append({
            "Ticket ID": entry.entry_id,
            "Customer": entry.display_name,
            "Category": entry.category.value,
            "Status": entry.status.value,
            "Review": entry.review_status.value,
            "Check-In": format_timestamp(
                entry.check_in_at
            ),
        })

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True,
    )


def display_source(recommendation):

    sources = {
        "AI-GEMINI-01": "Google Gemini AI",
        "FALLBACK-01": "Rule-Based Fallback",
        "MANUAL-01": "Manual Review Required",
        "CLASS-01": "Rule-Based Classification",
    }

    source = sources.get(
        recommendation.rule_id,
        recommendation.rule_id
    )

    if recommendation.rule_id == "AI-GEMINI-01":

        st.success(f"Source: {source}")

    elif recommendation.rule_id in (
        "FALLBACK-01",
        "MANUAL-01",
    ):

        st.warning(f"Source: {source}")

    else:

        st.info(f"Source: {source}")

    st.caption(
        f"Reference: {recommendation.rule_id}"
    )


# SIDEBAR AND ROLE SELECTION

with st.sidebar:

    st.title("📋 QueueAssist")

    st.caption(
        "AI-Assisted Retail Queue Management"
    )

    st.divider()

    users = {
        user.user_id: user
        for user in service.security.get_demo_users()
    }

    selected_user = st.selectbox(
        "Demo Identity",
        list(users.keys()),
        format_func=lambda user_id: (
            users[user_id].display_name
        ),
    )

    service.set_actor(selected_user)

    st.write(
        f"**Role:** {service.current_user.role.value}"
    )

    st.caption(
        "Simulated identity for educational testing. "
        "This is not production authentication."
    )

    st.divider()

    pages = ["Dashboard"]

    if allowed(Permission.CHECK_IN):
        pages.append("Customer Check-In")

    pages.append("Manage Queue")
    pages.append("Customer History")

    if allowed(Permission.RESOLVE_ESCALATION):
        pages.append("Supervisor Workspace")

    if allowed(Permission.VIEW_AUDIT):
        pages.append("Audit Trail")

    page = st.radio(
        "Workspace",
        pages,
        key=f"workspace_{selected_user}",
    )

    st.divider()

    if service.ai_agent.client is not None:

        st.success("Gemini client configured")

    else:

        st.warning("Rule-based mode")

    st.caption(
        "Client configuration does not guarantee "
        "live API availability."
    )

    st.divider()

    st.warning(
        "Educational prototype. "
        "Use fictional customer information only."
    )

    st.caption(
        "QueueAssist — CEN4010 Final Project"
    )


show_notification()


# PAGE 1: DASHBOARD

if page == "Dashboard":

    st.title("Employee Dashboard")

    st.write(
        "Monitor customer activity "
        "and service operations."
    )

    display_statistics()

    st.divider()

    left, right = st.columns([2, 1])

    with left:

        st.subheader("Active Customer Queue")

        display_queue_table(
            service.get_queue()
        )

    with right:

        st.subheader("Next Customer")

        waiting = [
            entry
            for entry in service.get_queue()
            if entry.status == CustomerStatus.WAITING
        ]

        if not waiting:

            st.success("No customers are waiting.")

        elif not allowed(
            Permission.GENERATE_RECOMMENDATION
        ):

            st.info(
                "Your role has read-only access."
            )

        else:

            st.info(
                "QueueAssist uses first-in, "
                "first-out ordering."
            )

            if st.button(
                "Recommend Next Customer",
                type="primary",
                use_container_width=True,
            ):

                try:

                    recommendation = (
                        service.suggest_next()
                    )

                    if recommendation:

                        st.session_state.next_recommendation = (
                            recommendation
                        )

                except (ValueError, AuthorizationError) as error:

                    st.error(str(error))

            recommendation = st.session_state.get(
                "next_recommendation"
            )

            if recommendation:

                entry = service.get_entry(
                    recommendation.entry_id
                )

                if (
                    entry.status == CustomerStatus.WAITING
                    and entry.entry_id == waiting[0].entry_id
                ):

                    st.write(
                        f"**Customer:** {entry.display_name}"
                    )

                    st.write(
                        f"Category: {entry.category.value}"
                    )

                    st.write(
                        recommendation.explanation
                    )

                    st.caption(
                        f"Rule: {recommendation.rule_id}"
                    )

                    st.warning(
                        "The employee makes "
                        "the final service decision."
                    )

                else:

                    st.info(
                        "The previous recommendation "
                        "is outdated. Generate a new one."
                    )

    st.divider()

    st.subheader("System Overview")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("**AI Classification**")

        st.write(
            "Gemini recommends a service category "
            "from a synthetic customer visit reason."
        )

    with col2:

        st.markdown("**Human Oversight**")

        st.write(
            "Employees retain control over "
            "classification and routing decisions."
        )

    with col3:

        st.markdown("**Role-Based Authorization**")

        st.write(
            "Backend permission checks restrict "
            "actions according to the selected demo role."
        )


# PAGE 2: CUSTOMER CHECK-IN

elif page == "Customer Check-In":

    st.title("Customer Check-In")

    st.info(
        "Use fictional names such as Customer 001. "
        "Never enter real customer account information."
    )

    with st.form(
        "customer_check_in",
        clear_on_submit=True,
    ):

        display_name = st.text_input(
            "Customer Display Name",
            placeholder="Customer 001",
            max_chars=80,
        )

        visit_reason = st.text_area(
            "Reason for Visit",
            placeholder=(
                "I would like to replace "
                "my current phone."
            ),
            max_chars=500,
            height=140,
        )

        synthetic_confirmed = st.checkbox(
            "I confirm that all information is fictional."
        )

        submitted = st.form_submit_button(
            "Check In and Classify",
            type="primary",
            use_container_width=True,
        )

    if submitted:

        if not synthetic_confirmed:

            st.error(
                "Confirm that the information is fictional."
            )

        else:

            try:

                entry = service.check_in(
                    display_name,
                    visit_reason
                )

                st.session_state.last_check_in = (
                    entry.entry_id
                )

                st.success(
                    f"Ticket created for {entry.display_name}."
                )

                with st.spinner(
                    "Generating classification..."
                ):

                    service.classify_customer(
                        entry.entry_id
                    )

            except (ValueError, AuthorizationError) as error:

                st.error(str(error))

    last_entry_id = st.session_state.get(
        "last_check_in"
    )

    if last_entry_id:

        entry = service.get_entry(last_entry_id)

        recommendations = [
            rec
            for rec in service.get_recommendations(
                last_entry_id
            )
            if rec.kind == "Classification"
        ]

        if recommendations:

            recommendation = recommendations[-1]

            st.divider()

            st.subheader("Classification Result")

            with st.container(border=True):

                st.write(
                    f"**Ticket ID:** {entry.entry_id}"
                )

                st.write(
                    f"**Customer:** {entry.display_name}"
                )

                st.write(
                    "**Suggested Category:** "
                    f"{recommendation.candidate_value}"
                )

                st.write(
                    recommendation.explanation
                )

                display_source(recommendation)

                st.write(
                    "**Review Status:** "
                    f"{recommendation.review_status.value}"
                )

                if (
                    recommendation.review_status
                    == ReviewStatus.PENDING
                ):

                    st.warning(
                        "Open Manage Queue to review "
                        "the recommendation."
                    )


# PAGE 3: MANAGE QUEUE

elif page == "Manage Queue":

    st.title("Manage Customer Queue")

    display_statistics()

    st.divider()

    entries = service.get_queue()

    if not entries:

        st.info("The customer queue is empty.")

    else:

        display_queue_table(entries)

        selected_id = st.selectbox(
            "Select a Customer",
            [entry.entry_id for entry in entries],
            format_func=lambda entry_id: (
                f"{service.get_entry(entry_id).display_name}"
                f" — "
                f"{service.get_entry(entry_id).status.value}"
                f" ({entry_id})"
            ),
        )

        entry = service.get_entry(selected_id)

        st.divider()

        st.subheader(
            f"Customer Details — {entry.display_name}"
        )

        col1, col2, col3 = st.columns(3)

        col1.write(
            f"**Category:** {entry.category.value}"
        )

        col2.write(
            f"**Status:** {entry.status.value}"
        )

        col3.write(
            f"**Review:** {entry.review_status.value}"
        )

        st.write(
            f"**Visit Reason:** {entry.visit_reason}"
        )

        st.caption(
            f"Checked in: "
            f"{format_timestamp(entry.check_in_at)}"
        )

        if entry.escalation_reason:

            st.write(
                "**Escalation Reason:** "
                f"{entry.escalation_reason}"
            )

        if not allowed(Permission.UPDATE_STATUS):

            st.info(
                "Read-only mode: your role cannot "
                "modify customer tickets."
            )

        else:

            classification_tab, routing_tab, status_tab = (
                st.tabs([
                    "AI Classification",
                    "Service Routing",
                    "Status Management",
                ])
            )

           
            # CLASSIFICATION REVIEW

            with classification_tab:

                st.subheader("Classification Review")

                recommendations = [
                    rec
                    for rec in service.get_recommendations(
                        entry.entry_id
                    )
                    if rec.kind == "Classification"
                ]

                pending = [
                    rec
                    for rec in recommendations
                    if rec.review_status == ReviewStatus.PENDING
                ]

                if not pending:

                    if recommendations:

                        latest = recommendations[-1]

                        st.write(
                            "**Previous Recommendation:** "
                            f"{latest.candidate_value}"
                        )

                        st.write(
                            "**Review Result:** "
                            f"{latest.review_status.value}"
                        )

                        display_source(latest)

                    if st.button(
                        "Generate Classification",
                        type="primary",
                        key=f"classify_{entry.entry_id}",
                    ):

                        try:

                            with st.spinner(
                                "Generating classification..."
                            ):

                                service.classify_customer(
                                    entry.entry_id
                                )

                            notify(
                                "Classification generated."
                            )

                        except (
                            ValueError,
                            AuthorizationError
                        ) as error:

                            st.error(str(error))

                else:

                    recommendation = pending[-1]

                    with st.container(border=True):

                        st.caption("Suggested Category")

                        st.subheader(
                            recommendation.candidate_value
                        )

                        st.write(
                            recommendation.explanation
                        )

                        display_source(recommendation)

                        st.caption(
                            "Input reference: "
                            f"{recommendation.reason_reference}"
                        )

                        st.warning(
                            "Employee approval is required."
                        )

                    categories = [
                        category.value
                        for category in ServiceCategory
                        if category != ServiceCategory.UNKNOWN
                    ]

                    selected_category = st.selectbox(
                        "Employee-Selected Category",
                        categories,
                        index=None,
                        placeholder="Select a category",
                        key=(
                            f"category_"
                            f"{recommendation.recommendation_id}"
                        ),
                    )

                    accept, correct, reject = st.columns(3)

                    with accept:

                        if st.button(
                            "Accept AI Suggestion",
                            type="primary",
                            use_container_width=True,
                            disabled=(
                                recommendation.candidate_value
                                == ServiceCategory.UNKNOWN.value
                            ),
                        ):

                            try:

                                service.review_classification(
                                    recommendation.recommendation_id
                                )

                                notify(
                                    "Classification accepted."
                                )

                            except (
                                ValueError,
                                AuthorizationError
                            ) as error:

                                st.error(str(error))

                    with correct:

                        if st.button(
                            "Apply Correction",
                            use_container_width=True,
                            disabled=(
                                selected_category is None
                                or selected_category
                                == recommendation.candidate_value
                            ),
                        ):

                            try:

                                service.review_classification(
                                    recommendation.recommendation_id,
                                    selected_category=selected_category
                                )

                                notify(
                                    "Employee correction applied."
                                )

                            except (
                                ValueError,
                                AuthorizationError
                            ) as error:

                                st.error(str(error))

                    with reject:

                        if st.button(
                            "Reject Suggestion",
                            use_container_width=True,
                        ):

                            try:

                                service.review_classification(
                                    recommendation.recommendation_id,
                                    reject=True
                                )

                                notify(
                                    "Classification rejected."
                                )

                            except (
                                ValueError,
                                AuthorizationError
                            ) as error:

                                st.error(str(error))

            # ROUTING REVIEW

            with routing_tab:

                st.subheader("Service Routing")

                st.write(
                    "Routing recommendations use "
                    "approved deterministic rules."
                )

                classification_approved = (
                    entry.category != ServiceCategory.UNKNOWN
                    and entry.review_status in (
                        ReviewStatus.ACCEPTED,
                        ReviewStatus.CORRECTED,
                    )
                )

                if not classification_approved:

                    st.warning(
                        "An approved classification "
                        "is required before routing."
                    )

                else:

                    if st.button(
                        "Generate Routing Recommendation",
                        type="primary",
                        key=f"route_{entry.entry_id}",
                    ):

                        try:

                            route = service.suggest_route(
                                entry.entry_id
                            )

                            st.success(
                                "Routing recommendation generated: "
                                f"{route.candidate_value}"
                            )

                        except (
                            ValueError,
                            AuthorizationError
                        ) as error:

                            st.error(str(error))

                    routing_recommendations = [
                        rec
                        for rec in service.get_recommendations(
                            entry.entry_id
                        )
                        if rec.kind == "Routing"
                    ]

                    if routing_recommendations:

                        route = routing_recommendations[-1]

                        with st.container(border=True):

                            st.caption(
                                "Most Recent Routing Recommendation"
                            )

                            st.subheader(
                                route.candidate_value
                            )

                            st.write(
                                route.explanation
                            )

                            st.caption(
                                f"Routing Rule: {route.rule_id}"
                            )

                            st.write(
                                "**Review Status:** "
                                f"{route.review_status.value}"
                            )

                            st.warning(
                                "The employee retains final "
                                "authority over service assignments."
                            )

                        if (
                            route.review_status
                            == ReviewStatus.PENDING
                        ):

                            selected_route = st.selectbox(
                                "Alternative Service Assignment",
                                APPROVED_ROUTES,
                                index=None,
                                placeholder="Select an alternative",
                                key=(
                                    f"override_"
                                    f"{route.recommendation_id}"
                                ),
                            )

                            accept, override, reject = (
                                st.columns(3)
                            )

                            with accept:

                                if st.button(
                                    "Accept Route",
                                    type="primary",
                                    use_container_width=True,
                                ):

                                    try:

                                        decision = service.review_routing(
                                            route.recommendation_id
                                        )

                                        notify(
                                            "Routing accepted: "
                                            f"{decision.selected_value}"
                                        )

                                    except (
                                        ValueError,
                                        AuthorizationError
                                    ) as error:

                                        st.error(str(error))

                            with override:

                                if st.button(
                                    "Override Route",
                                    use_container_width=True,
                                    disabled=(
                                        selected_route is None
                                        or selected_route
                                        == route.candidate_value
                                    ),
                                ):

                                    try:

                                        decision = service.review_routing(
                                            route.recommendation_id,
                                            selected_route=selected_route
                                        )

                                        notify(
                                            "Routing overridden: "
                                            f"{decision.selected_value}"
                                        )

                                    except (
                                        ValueError,
                                        AuthorizationError
                                    ) as error:

                                        st.error(str(error))

                            with reject:

                                if st.button(
                                    "Reject Route",
                                    use_container_width=True,
                                ):

                                    try:

                                        service.review_routing(
                                            route.recommendation_id,
                                            reject=True
                                        )

                                        notify(
                                            "Routing recommendation rejected."
                                        )

                                    except (
                                        ValueError,
                                        AuthorizationError
                                    ) as error:

                                        st.error(str(error))

                        else:

                            st.info(
                                "This recommendation is no "
                                "longer pending. Its review "
                                "status is recorded."
                            )

            # STATUS MANAGEMENT


            with status_tab:

                st.subheader("Customer Status")

                st.write(
                    f"Current status: **{entry.status.value}**"
                )

                if (
                    entry.status == CustomerStatus.ESCALATED
                    and not allowed(
                        Permission.RESOLVE_ESCALATION
                    )
                ):

                    st.warning(
                        "Supervisor authorization is "
                        "required to resolve this escalation."
                    )

                else:

                    transitions = {

                        CustomerStatus.WAITING: [
                            CustomerStatus.BEING_ASSISTED,
                            CustomerStatus.ESCALATED,
                        ],

                        CustomerStatus.BEING_ASSISTED: [
                            CustomerStatus.WAITING,
                            CustomerStatus.ESCALATED,
                            CustomerStatus.COMPLETED,
                        ],

                        CustomerStatus.ESCALATED: [
                            CustomerStatus.WAITING,
                            CustomerStatus.BEING_ASSISTED,
                        ],
                    }

                    statuses = transitions.get(
                        entry.status,
                        []
                    )

                    if statuses:

                        new_status = st.selectbox(
                            "New Status",
                            statuses,
                            format_func=lambda status: (
                                status.value
                            ),
                            key=f"status_{entry.entry_id}",
                        )

                        escalation_reason = ""

                        if new_status == CustomerStatus.ESCALATED:

                            escalation_reason = st.text_area(
                                "Reason for Escalation",
                                placeholder=(
                                    "Supervisor assistance required."
                                ),
                                max_chars=500,
                                key=f"escalation_{entry.entry_id}",
                            )

                        if st.button(
                            "Update Customer Status",
                            type="primary",
                            key=f"update_{entry.entry_id}",
                        ):

                            try:

                                service.update_status(
                                    entry.entry_id,
                                    new_status,
                                    escalation_reason=escalation_reason,
                                )

                                notify(
                                    "Customer status updated."
                                )

                            except (
                                ValueError,
                                AuthorizationError
                            ) as error:

                                st.error(str(error))


# PAGE 4: CUSTOMER HISTORY

elif page == "Customer History":

    st.title("Customer History")

    completed_entries = [
        entry
        for entry in service.get_queue(
            include_completed=True
        )
        if entry.status == CustomerStatus.COMPLETED
    ]

    st.metric(
        "Completed Tickets",
        len(completed_entries)
    )

    display_queue_table(completed_entries)

    for entry in completed_entries:

        with st.expander(
            f"{entry.display_name} — {entry.entry_id}"
        ):

            st.write(
                f"**Category:** {entry.category.value}"
            )

            st.write(
                f"**Visit Reason:** {entry.visit_reason}"
            )

            st.write(
                f"**Status:** {entry.status.value}"
            )

            st.write(
                "**Review Status:** "
                f"{entry.review_status.value}"
            )

            st.write(
                "**Check-In:** "
                f"{format_timestamp(entry.check_in_at)}"
            )


# PAGE 5: SUPERVISOR WORKSPACE

elif page == "Supervisor Workspace":

    st.title("Supervisor Workspace")

    st.write(
        "Review and resolve escalated customer tickets."
    )

    if not allowed(Permission.RESOLVE_ESCALATION):

        st.error("Supervisor authorization required.")

    else:

        escalated_entries = [
            entry
            for entry in service.get_queue()
            if entry.status == CustomerStatus.ESCALATED
        ]

        st.metric(
            "Escalated Tickets",
            len(escalated_entries)
        )

        if not escalated_entries:

            st.success("No escalated tickets require review.")

        else:

            display_queue_table(escalated_entries)

            selected_id = st.selectbox(
                "Select Escalated Customer",
                [
                    entry.entry_id
                    for entry in escalated_entries
                ],
                format_func=lambda entry_id: (
                    service.get_entry(entry_id).display_name
                ),
            )

            entry = service.get_entry(selected_id)

            with st.container(border=True):

                st.subheader(entry.display_name)

                st.write(
                    f"**Category:** {entry.category.value}"
                )

                st.write(
                    f"**Visit Reason:** {entry.visit_reason}"
                )

                st.warning(
                    f"Escalation Reason: "
                    f"{entry.escalation_reason}"
                )

                resolution = st.selectbox(
                    "Resolution",
                    [
                        CustomerStatus.WAITING,
                        CustomerStatus.BEING_ASSISTED,
                    ],
                    format_func=lambda status: status.value,
                )

                if st.button(
                    "Resolve Escalation",
                    type="primary",
                ):

                    try:

                        service.update_status(
                            entry.entry_id,
                            resolution
                        )

                        notify(
                            "Supervisor resolved escalation."
                        )

                    except (
                        ValueError,
                        AuthorizationError
                    ) as error:

                        st.error(str(error))


# PAGE 6: AUDIT TRAIL

elif page == "Audit Trail":

    st.title("Audit Trail")

    st.write(
        "Supervisor access to system actions "
        "and employee review decisions."
    )

    try:

        events = service.get_audit_events()

        st.metric(
            "Recorded Audit Events",
            len(events)
        )

        if events:

            event_types = sorted({
                event.event_type
                for event in events
            })

            selected_type = st.selectbox(
                "Filter by Event Type",
                ["All Events"] + event_types,
            )

            filtered_events = [
                event
                for event in events
                if (
                    selected_type == "All Events"
                    or event.event_type == selected_type
                )
            ]

            rows = []

            for event in reversed(filtered_events):

                rows.append({
                    "Timestamp": format_timestamp(
                        event.timestamp
                    ),
                    "Actor": event.actor_id,
                    "Ticket ID": event.entry_id,
                    "Event": event.event_type,
                    "Details": event.details,
                })

            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True,
            )

        else:

            st.info("No audit events recorded.")

        st.divider()

        st.subheader("Employee Review Decisions")

        decisions = service.get_review_decisions()

        if decisions:

            decision_rows = []

            for decision in reversed(decisions):

                decision_rows.append({
                    "Timestamp": format_timestamp(
                        decision.timestamp
                    ),
                    "Employee": decision.actor_id,
                    "Recommendation ID": (
                        decision.recommendation_id
                    ),
                    "Action": decision.action,
                    "Selected Value": decision.selected_value,
                })

            st.dataframe(
                decision_rows,
                use_container_width=True,
                hide_index=True,
            )

        else:

            st.info("No employee review decisions recorded.")

    except AuthorizationError as error:

        st.error(str(error))


# FOOTER

st.divider()

st.caption(
    "QueueAssist | AI-Assisted Customer Queue "
    "and Priority Assistant | Educational Prototype"
)
