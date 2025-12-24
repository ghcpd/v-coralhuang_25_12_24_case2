"""
Formatters subpackage for user display.
Supports compact, table, and JSON formats.
"""

from typing import List, Dict, Any
from abc import ABC, abstractmethod
import json
from datetime import datetime


class Formatter(ABC):
    """Base formatter interface."""

    @abstractmethod
    def format(self, users: List[Dict[str, Any]]) -> str:
        """Format users into string output."""
        pass


class CompactFormatter(Formatter):
    """Compact single-line format."""

    def format(self, users: List[Dict[str, Any]]) -> str:
        """Format users in compact form: ID=X | NAME=Y | EMAIL=Z ..."""
        lines = []
        for user in users:
            parts = [
                f"ID={user.get('id', 'N/A')}",
                f"NAME={user.get('name', '')}",
                f"EMAIL={user.get('email', '')}",
                f"ROLE={user.get('role', '')}",
                f"STATUS={user.get('status', '')}",
            ]
            lines.append(" | ".join(parts))
        return "\n".join(lines)


class TableFormatter(Formatter):
    """Table format with aligned columns."""

    def format(self, users: List[Dict[str, Any]]) -> str:
        """Format users as aligned table."""
        if not users:
            return "No users to display."

        # Determine column widths
        headers = ["ID", "Name", "Email", "Role", "Status"]
        cols = {h: len(h) for h in headers}

        for user in users:
            cols["ID"] = max(cols["ID"], len(str(user.get("id", "N/A"))))
            cols["Name"] = max(cols["Name"], len(str(user.get("name", ""))))
            cols["Email"] = max(cols["Email"], len(str(user.get("email", ""))))
            cols["Role"] = max(cols["Role"], len(str(user.get("role", ""))))
            cols["Status"] = max(cols["Status"], len(str(user.get("status", ""))))

        # Build header
        header_row = " | ".join(h.ljust(cols[h]) for h in headers)
        separator = "-" * len(header_row)

        lines = [separator, header_row, separator]

        # Add rows
        for user in users:
            row = " | ".join(
                str(user.get(col.lower().replace(" ", "_"), "")).ljust(cols[col])
                if col != "ID"
                else str(user.get("id", "N/A")).ljust(cols[col])
                for col in headers
            )
            lines.append(row)

        lines.append(separator)
        return "\n".join(lines)


class JSONFormatter(Formatter):
    """JSON format."""

    def format(self, users: List[Dict[str, Any]]) -> str:
        """Format users as JSON array."""
        return json.dumps(users, indent=2, default=str)


# Formatter registry
_formatters = {
    "compact": CompactFormatter(),
    "table": TableFormatter(),
    "json": JSONFormatter(),
}


def get_formatter(name: str) -> Formatter:
    """Get formatter by name."""
    if name not in _formatters:
        raise ValueError(
            f"Unknown formatter: {name}. Available: {list(_formatters.keys())}"
        )
    return _formatters[name]


def register_formatter(name: str, formatter: Formatter):
    """Register a custom formatter."""
    _formatters[name] = formatter


def list_formatters() -> List[str]:
    """List available formatter names."""
    return list(_formatters.keys())
