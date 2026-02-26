"""Custom exceptions for ai-lead-router."""


class LeadRouterError(Exception):
    """Base exception."""


class ScoringError(LeadRouterError):
    pass


class RoutingError(LeadRouterError):
    pass


class NotificationError(LeadRouterError):
    pass


class SheetsSyncError(LeadRouterError):
    pass


class LeadNotFoundError(LeadRouterError):
    pass
