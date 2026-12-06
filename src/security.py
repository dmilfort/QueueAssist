from dataclasses import dataclass
from enum import Enum


class Role(str, Enum):

    EMPLOYEE = "Employee"
    SUPERVISOR = "Supervisor"
    VIEWER = "Viewer"


class Permission(str, Enum):

    VIEW_QUEUE = "view_queue"
    CHECK_IN = "check_in"
    GENERATE_RECOMMENDATION = "generate_recommendation"
    REVIEW_CLASSIFICATION = "review_classification"
    REVIEW_ROUTING = "review_routing"
    UPDATE_STATUS = "update_status"
    ESCALATE = "escalate"
    RESOLVE_ESCALATION = "resolve_escalation"
    VIEW_AUDIT = "view_audit"


@dataclass(frozen=True)
class User:

    user_id: str
    display_name: str
    role: Role


ROLE_PERMISSIONS = {

    Role.EMPLOYEE: {
        Permission.VIEW_QUEUE,
        Permission.CHECK_IN,
        Permission.GENERATE_RECOMMENDATION,
        Permission.REVIEW_CLASSIFICATION,
        Permission.REVIEW_ROUTING,
        Permission.UPDATE_STATUS,
        Permission.ESCALATE,
    },

    Role.SUPERVISOR: set(Permission),

    Role.VIEWER: {
        Permission.VIEW_QUEUE,
    },
}


DEMO_USERS = {

    "demo_employee": User(
        user_id="demo_employee",
        display_name="Demo Employee",
        role=Role.EMPLOYEE,
    ),

    "demo_supervisor": User(
        user_id="demo_supervisor",
        display_name="Demo Supervisor",
        role=Role.SUPERVISOR,
    ),

    "demo_viewer": User(
        user_id="demo_viewer",
        display_name="Demo Viewer",
        role=Role.VIEWER,
    ),
}


class AuthorizationError(PermissionError):

    pass


class SecurityService:

    def get_user(self, user_id):

        if user_id not in DEMO_USERS:

            raise AuthorizationError(
                "Unknown user identity."
            )

        return DEMO_USERS[user_id]

    def has_permission(self, user_id, permission):

        user = self.get_user(user_id)

        permission = Permission(permission)

        permissions = ROLE_PERMISSIONS.get(
            user.role,
            set()
        )

        return permission in permissions

    def require_permission(self, user_id, permission):

        if not self.has_permission(
            user_id,
            permission
        ):

            raise AuthorizationError(
                f"Permission denied: "
                f"{Permission(permission).value}"
            )

        return True

    def get_demo_users(self):

        return list(DEMO_USERS.values())
