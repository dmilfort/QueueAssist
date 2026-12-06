import pytest

from src.security import (
    SecurityService,
    AuthorizationError,
    Permission,
    Role,
)


@pytest.fixture
def security():

    return SecurityService()


def test_employee_identity(security):

    user = security.get_user("demo_employee")

    assert user.role == Role.EMPLOYEE


def test_supervisor_identity(security):

    user = security.get_user("demo_supervisor")

    assert user.role == Role.SUPERVISOR


def test_viewer_identity(security):

    user = security.get_user("demo_viewer")

    assert user.role == Role.VIEWER


def test_unknown_user_rejected(security):

    with pytest.raises(AuthorizationError):

        security.get_user("unknown_user")


def test_employee_can_check_in(security):

    assert security.has_permission(
        "demo_employee",
        Permission.CHECK_IN
    )


def test_employee_can_review_classification(security):

    assert security.has_permission(
        "demo_employee",
        Permission.REVIEW_CLASSIFICATION
    )


def test_employee_can_review_routing(security):

    assert security.has_permission(
        "demo_employee",
        Permission.REVIEW_ROUTING
    )


def test_employee_can_escalate(security):

    assert security.has_permission(
        "demo_employee",
        Permission.ESCALATE
    )


def test_employee_cannot_resolve_escalation(security):

    assert not security.has_permission(
        "demo_employee",
        Permission.RESOLVE_ESCALATION
    )


def test_employee_cannot_view_audit(security):

    assert not security.has_permission(
        "demo_employee",
        Permission.VIEW_AUDIT
    )


def test_supervisor_has_all_permissions(security):

    for permission in Permission:

        assert security.has_permission(
            "demo_supervisor",
            permission
        )


def test_viewer_can_view_queue(security):

    assert security.has_permission(
        "demo_viewer",
        Permission.VIEW_QUEUE
    )


def test_viewer_cannot_check_in(security):

    assert not security.has_permission(
        "demo_viewer",
        Permission.CHECK_IN
    )


def test_viewer_cannot_review_recommendations(security):

    assert not security.has_permission(
        "demo_viewer",
        Permission.REVIEW_CLASSIFICATION
    )

    assert not security.has_permission(
        "demo_viewer",
        Permission.REVIEW_ROUTING
    )


def test_unauthorized_action_raises_error(security):

    with pytest.raises(AuthorizationError):

        security.require_permission(
            "demo_viewer",
            Permission.UPDATE_STATUS
        )


def test_authorized_action_succeeds(security):

    assert security.require_permission(
        "demo_supervisor",
        Permission.RESOLVE_ESCALATION
    )


def test_demo_user_count(security):

    assert len(security.get_demo_users()) == 3
