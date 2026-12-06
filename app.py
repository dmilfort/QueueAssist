import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from src.ai_agent import AIAgent
from src.database import Database
from src.queue_service import QueueService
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


# APPLICATION STYLING

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(128, 128, 128, 0.3);
            border-radius: 12px;
            padding: 18px;
        }

        div[data-testid="stSidebar"] {
            border-right: 1px solid rgba(128, 128, 128, 0.2);
        }

        .app-subtitle {
            color: #888888;
            font-size: 16px;
            margin-bottom: 20px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# INITIALIZE SERVICES

if "queue_service" not in st.session_state:

    database = Database(
        os.getenv(
            "DATABASE_PATH",
            "data/queueassist.db"
        )
    )

    ai_agent = AIAgent()

    st.session_state.queue_service = QueueService(
        database=database,
        ai_agent=ai_agent,
    )


service = st.session_state.queue_service

ACTOR_ID = "demo_employee"


# HELPER FUNCTIONS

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

    col1.metric(
        "Waiting",
        stats["waiting"]
    )

    col2.metric(
        "Being Assisted",
        stats["being_assisted"]
    )

    col3.metric(
        "Escalated",
        stats["escalated"]
    )

    col4.metric(
        "Completed",
        stats["completed"]
    )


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


# SIDEBAR NAVIGATION

with st.sidebar:

    st.title("📋 QueueAssist")

    st.caption(
        "AI-Assisted Retail Queue Management"
    )

    st.divider()

    page = st.radio(
        "Workspace",
        [
            "Dashboard",
            "Customer Check-In",
            "Manage Queue",
            "Customer History",
            "Audit Trail",
        ],
    )

    st.divider()

    st.subheader("Session")

    st.write("**Employee:** Demo Employee")
    st.write("**Role:** Employee (simulated)")

    if service.ai_agent.client is not None:
        st.success("Gemini client configured")
    else:
        st.warning("Rule-based mode")

    st.caption(
        "A configured client does not guarantee "
        "live API availability."
    )

    st.divider()

    st.warning(
        "Prototype environment. "
        "Use fictional customer information only."
    )

    st.caption("QueueAssist — CEN4010 Final Project")


# GLOBAL NOTIFICATIONS

show_notification()


# PAGE 1: DASHBOARD

if page == "Dashboard":

    st.title("Employee Dashboard")

    st.markdown(
        '<p class="app-subtitle">'
        'Monitor customer activity and service operations.'
        '</p>',
        unsafe_allow_html=True,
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

        if waiting:

            st.info(
                "QueueAssist uses first-in, "
                "first-out ordering."
            )

            if st.button(
                "Recommend Next Customer",
                type="primary",
                use_container_width=True,
            ):

                recommendation = service.suggest_next()

                if recommendation:

                    st.session_state.next_recommendation = (
                        recommendation
                    )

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

                    st.markdown(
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
                        "This is a recommendation only. "
                        "The employee makes the final decision."
                    )

                else:
                    st.info(
                        "The previous recommendation is "
                        "outdated. Generate a new one."
                    )

        else:
            st.success("No customers are waiting.")

    st.divider()

    st.subheader("System Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**AI Classification**")
        st.write(
            "Gemini recommends a service category "
            "based on the customer's visit reason."
        )

    with col2:
        st.markdown("**Human Oversight**")
        st.write(
            "Employees retain control over "
            "classification and service decisions."
        )

    with col3:
        st.markdown("**Traceability**")
        st.write(
            "Recommendations, reviews, and status "
            "changes are recorded in the audit trail."
        )


# PAGE 2: CUSTOMER CHECK-IN


elif page == "Customer Check-In":

    st.title("Customer Check-In")

    st.write(
        "Create a customer ticket and generate "
        "an AI-assisted service classification."
    )

    st.info(
        "Use synthetic names such as Customer 001. "
        "Do not enter real names, phone numbers, "
        "email addresses, or account information."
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
                "Example: I would like to replace "
                "my current phone with a newer model."
            ),
            max_chars=500,
            height=140,
        )

        synthetic_confirmed = st.checkbox(
            "I confirm that all entered "
            "information is fictional."
        )

        submitted = st.form_submit_button(
            "Check In and Classify",
            type="primary",
            use_container_width=True,
        )

    if submitted:

        if not synthetic_confirmed:

            st.error(
                "Confirm that the information "
                "is fictional before continuing."
            )

        else:

            try:

                entry = service.check_in(
                    display_name,
                    visit_reason,
                    actor_id=ACTOR_ID,
                )

                st.success(
                    f"Ticket created for "
                    f"{entry.display_name}."
                )

                with st.spinner(
                    "Generating classification..."
                ):

                    recommendation = (
                        service.classify_customer(
                            entry.entry_id
                        )
                    )

                st.session_state.last_check_in = (
                    entry.entry_id
                )

            except ValueError as error:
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
                    "**Explanation:** "
                    f"{recommendation.explanation}"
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
                        "Employee approval is required. "
                        "Open Manage Queue to review "
                        "this recommendation."
                    )


# PAGE 3: MANAGE QUEUE

elif page == "Manage Queue":

    st.title("Manage Customer Queue")

    display_statistics()

    st.divider()

    entries = service.get_queue()

    if not entries:

        st.info(
            "The queue is empty. "
            "Create a customer ticket first."
        )

    else:

        display_queue_table(entries)

        entry_ids = [
            entry.entry_id
            for entry in entries
        ]

        selected_id = st.selectbox(
            "Select a Customer",
            entry_ids,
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

                else:

                    st.info(
                        "No classification has been "
                        "generated for this ticket."
                    )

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

                    except ValueError as error:
                        st.error(str(error))

            else:

                recommendation = pending[-1]

                with st.container(border=True):

                    st.markdown(
                        "**Suggested Category**"
                    )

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
                        "The AI recommendation is not "
                        "automatically applied."
                    )

                approved_categories = [
                    category.value
                    for category in ServiceCategory
                    if category != ServiceCategory.UNKNOWN
                ]

                default_index = 0

                if (
                    recommendation.candidate_value
                    in approved_categories
                ):

                    default_index = (
                        approved_categories.index(
                            recommendation.candidate_value
                        )
                    )

                selected_category = st.selectbox(
                    "Employee-Selected Category",
                    approved_categories,
                    index=default_index,
                    key=(
                        f"category_"
                        f"{recommendation.recommendation_id}"
                    ),
                )

                accept_col, correct_col, reject_col = (
                    st.columns(3)
                )

                with accept_col:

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
                                recommendation.recommendation_id,
                                actor_id=ACTOR_ID,
                            )

                            notify(
                                "AI classification accepted."
                            )

                        except ValueError as error:
                            st.error(str(error))

                with correct_col:

                    if st.button(
                        "Apply Correction",
                        use_container_width=True,
                        disabled=(
                            selected_category
                            == recommendation.candidate_value
                        ),
                    ):

                        try:

                            service.review_classification(
                                recommendation.recommendation_id,
                                selected_category=selected_category,
                                actor_id=ACTOR_ID,
                            )

                            notify(
                                "Employee correction applied."
                            )

                        except ValueError as error:
                            st.error(str(error))

                with reject_col:

                    if st.button(
                        "Reject Suggestion",
                        use_container_width=True,
                    ):

                        try:

                            service.review_classification(
                                recommendation.recommendation_id,
                                actor_id=ACTOR_ID,
                                reject=True,
                            )

                            notify(
                                "AI recommendation rejected."
                            )

                        except ValueError as error:
                            st.error(str(error))


        # SERVICE ROUTING

        with routing_tab:

            st.subheader("Service Routing")

            st.write(
                "Routing suggestions are generated "
                "using approved deterministic rules."
            )

            if entry.category == ServiceCategory.UNKNOWN:

                st.warning(
                    "Review the customer's classification "
                    "before generating a routing suggestion."
                )

            elif st.button(
                "Generate Routing Recommendation",
                type="primary",
                key=f"route_{entry.entry_id}",
            ):

                try:

                    service.suggest_route(
                        entry.entry_id
                    )

                    notify(
                        "Routing recommendation generated."
                    )

                except ValueError as error:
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

                    st.warning(
                        "This recommendation is advisory. "
                        "Verify the current category before "
                        "making a service assignment."
                    )

        # STATUS MANAGEMENT

        with status_tab:

            st.subheader("Customer Status")

            st.write(
                f"Current status: **{entry.status.value}**"
            )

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

            allowed_statuses = transitions.get(
                entry.status,
                []
            )

            if allowed_statuses:

                new_status = st.selectbox(
                    "New Status",
                    allowed_statuses,
                    format_func=lambda status: status.value,
                    key=f"status_{entry.entry_id}",
                )

                escalation_reason = ""

                if new_status == CustomerStatus.ESCALATED:

                    escalation_reason = st.text_area(
                        "Reason for Escalation",
                        placeholder=(
                            "Example: Supervisor assistance "
                            "is required."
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
                            actor_id=ACTOR_ID,
                            escalation_reason=escalation_reason,
                        )

                        notify(
                            "Customer status updated."
                        )

                    except ValueError as error:
                        st.error(str(error))


# PAGE 4: CUSTOMER HISTORY

elif page == "Customer History":

    st.title("Customer History")

    st.write(
        "View completed customer tickets "
        "and their service details."
    )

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

# PAGE 5: AUDIT TRAIL

elif page == "Audit Trail":

    st.title("Audit Trail")

    st.write(
        "Inspect recorded system actions, "
        "recommendations, and employee decisions."
    )

    events = service.audit.get_events()

    st.metric(
        "Recorded Audit Events",
        len(events)
    )

    if not events:

        st.info("No audit events have been recorded.")

    else:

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

        st.info(
            "No employee review decisions "
            "have been recorded."
        )


# FOOTER

st.divider()

st.caption(
    "QueueAssist | AI-Assisted Customer Queue "
    "and Priority Assistant | Educational Prototype"
)
